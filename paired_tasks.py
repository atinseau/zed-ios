"""Opt-in Zed tasks for a trusted Mac workspace. No SSH shell or PTY."""
import asyncio
import codecs
import hashlib
import json
import os
import secrets
import select
import signal
import stat
import sys

import paired_toolchains


class Refused(Exception):
    pass


def catalog(root, identity):
    flags = os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW
    try:
        folder = os.open(root, flags)
        try:
            if not os.path.samestat(identity, os.fstat(folder)):
                raise Refused("Le projet a changé.")
            config = os.open(".zed", flags, dir_fd=folder)
            try:
                fd = os.open("tasks.json", os.O_NOFOLLOW | os.O_RDONLY | os.O_NONBLOCK, dir_fd=config)
                with os.fdopen(fd, "rb") as f:
                    info = os.fstat(fd)
                    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                        raise Refused("Fichier de tâches non standard.")
                    data = f.read(131073)
            finally:
                os.close(config)
        finally:
            os.close(folder)
    except OSError as error:
        raise Refused("Ouvrez un projet avec un fichier .zed/tasks.json accessible.") from error
    if len(data) > 131072:
        raise Refused("Le fichier de tâches dépasse 128 Kio.")
    return dict(root=str(root), source=data.decode("utf-8-sig"),
                revision=hashlib.sha256(data).hexdigest(),
                shell=os.environ.get("SHELL") or "/bin/zsh")


async def confirm(request):
    """Only the Mac user can approve this exact invocation, never an SSH peer."""
    code = secrets.token_hex(3)
    reader = sys.stdin
    if not reader.isatty():
        return False
    with open("/dev/tty", "w", encoding="utf-8", buffering=1) as tty:
        if os.tcgetpgrp(reader.fileno()) != os.getpgrp():
            return False
        # ASCII JSON escapes newlines, bidi marks and control sequences supplied
        # by the project. Display the exact argv, cwd and environment overrides.
        tty.write("\nZed Duo · exécution avec les droits de votre compte Mac\n")
        tty.write(json.dumps(request, ensure_ascii=True, indent=2) + "\n")
        tty.write(f"Autoriser une fois en tapant {code} ou refuser avec Entrée\n")
        # macOS kqueue can reject /dev/tty. Poll the foreground terminal
        # without occupying the event loop or leaving a reader after cancellation.
        while not select.select([reader], [], [], 0)[0]:
            await asyncio.sleep(.075)
        return os.read(reader.fileno(), 1024).strip() == code.encode()


def validate(root, identity, req):
    if not isinstance(req, dict) or set(req) != {"revision", "program", "args", "cwd", "env"}:
        raise Refused("Requête de tâche incorrecte.")
    if req["revision"] != catalog(root, identity)["revision"]:
        raise Refused("Les tâches ont changé. Actualisez la liste.")
    args, env = req["args"], req["env"]
    if not isinstance(args, list) or not isinstance(env, dict):
        raise Refused("Arguments incorrects.")
    if not all(isinstance(s, str) and "\0" not in s for s in
               [req["cwd"], req["program"], *args, *env.values()]):
        raise Refused("Paramètre de tâche incorrect.")
    if any(not k or "=" in k or "\0" in k for k in env):
        raise Refused("Variable incorrecte.")
    cwd = (root / req["cwd"]).resolve(strict=True)
    if not cwd.is_relative_to(root.resolve(strict=True)) or not cwd.is_dir():
        raise Refused("Dossier de tâche hors du projet.")
    return cwd


async def stop_group(child):
    try:
        os.killpg(child.pid, signal.SIGTERM)
        await asyncio.sleep(.2)
        os.killpg(child.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    # A full pipe can keep asyncio.wait() pending after the process has exited.
    # Discard buffered data after cancellation. A detached process may still
    # hold a pipe open, so this cleanup also has a deadline.
    async with asyncio.timeout(3):
        while await child.stdout.read(32768):
            pass
        await child.wait()


async def run(root, identity, req, approve, send):
    selection = req.pop("toolchain", None) if isinstance(req, dict) else None
    cwd = validate(root, identity, req)
    req["cwd"] = str(cwd)
    overrides = req["env"]
    if selection is not None:
        req["env"] = paired_toolchains.task_environment(root, identity, selection, overrides)
    await send({"status": "approval"})
    async with asyncio.timeout(90):
        if not await approve(req):
            raise Refused("Tâche refusée sur le Mac.")
    if validate(root, identity, req) != cwd:
        raise Refused("Dossier modifié pendant la confirmation.")
    if selection is not None and paired_toolchains.task_environment(root, identity, selection, overrides) != req["env"]:
        raise Refused("Environnement Python modifié pendant la confirmation.")
    env = {k: os.environ[k] for k in ("PATH", "HOME", "USER", "LANG", "TMPDIR", "SHELL") if k in os.environ}
    env.update(TERM="dumb", NO_COLOR="1")
    env.update(req["env"])
    spawn = asyncio.create_task(asyncio.create_subprocess_exec(
        req["program"], *req["args"], cwd=cwd, env=env, start_new_session=True,
        stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT))
    try:
        child = await asyncio.shield(spawn)
    except asyncio.CancelledError:
        await stop_group(await spawn)
        raise
    try:
        await send({"status": "running"})
        decoder = codecs.getincrementaldecoder("utf-8")("replace")
        left = 512 * 1024
        async with asyncio.timeout(600):
            while chunk := await child.stdout.read(8192):
                left -= len(chunk)
                if left < 0:
                    raise Refused("Sortie supérieure à 512 Kio. Tâche arrêtée.")
                await send({"text": decoder.decode(chunk)})
            if tail := decoder.decode(b"", final=True):
                await send({"text": tail})
            return {"exit": await child.wait()}
    finally:
        if child.returncode is None or not child.stdout.at_eof():
            await stop_group(child)


async def serve(process, root, identity, lock, approve):
    async def send(frame):
        data = json.dumps(frame, ensure_ascii=False).encode()
        process.stdout.write(len(data).to_bytes(4, "big") + data)
        await process.stdout.drain()

    async def request():
        async with asyncio.timeout(10):
            size = int.from_bytes(await process.stdin.readexactly(4), "big")
            if not 0 < size <= 65536:
                raise Refused("Tâche trop volumineuse.")
            req = json.loads(await process.stdin.readexactly(size))
        if req == "catalog":
            return {"catalog": catalog(root, identity)}
        if lock.locked():
            raise Refused("Une tâche est déjà active sur le Mac.")
        async with lock:
            job = asyncio.create_task(run(root, identity, req, approve, send))
            stop = asyncio.create_task(process.stdin.read(1))
            try:
                done, _ = await asyncio.wait([job, stop], return_when=asyncio.FIRST_COMPLETED)
                if job in done:
                    return job.result()
                return {"cancelled": True}
            finally:
                for worker in (job, stop):
                    worker.cancel()
                await asyncio.gather(job, stop, return_exceptions=True)

    try:
        result = await request()
    except (Refused, paired_toolchains.Invalid) as exc:
        result = {"error": str(exc)}
    except TimeoutError:
        result = {"error": "Délai dépassé. Tâche arrêtée."}
    except (ValueError, OSError, asyncio.IncompleteReadError, RecursionError):
        result = {"error": "Vérifiez la tâche et le programme sur le Mac."}
    try:
        await send(result)
    finally:
        process.exit(0)
