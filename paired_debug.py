"""Opt-in LLDB launch sessions for the paired simulator, never raw DAP forwarding."""
import asyncio
import contextlib
import hashlib
import json
import os
from pathlib import Path
import stat

from paired_tasks import Refused, stop_group


def project_file(root, name, directory=False):
    if not isinstance(name, str) or not name or "\x00" in name:
        raise Refused("Chemin de débogage incorrect.")
    path = Path(name.replace("${ZED_WORKTREE_ROOT}", str(root)).replace("$ZED_WORKTREE_ROOT", str(root)))
    try:
        rel = (root / path).relative_to(root)
    except ValueError as exc:
        raise Refused("Chemin hors projet.") from exc
    if any(p in {"..", ".git"} for p in rel.parts):
        raise Refused("Chemin hors projet.")
    cur = root
    for part in rel.parts:
        cur /= part
        if cur.is_symlink():
            raise Refused("Lien symbolique refusé.")
    info = cur.lstat()
    if not (stat.S_ISDIR(info.st_mode) if directory else
            stat.S_ISREG(info.st_mode) and info.st_nlink == 1):
        raise Refused("Fichier de débogage non standard.")
    return cur


def validate(root, identity, req):
    if not os.path.samestat(root.lstat(), identity):
        raise Refused("Le projet a changé.")
    if not isinstance(req, dict) or set(req) != {"program", "cwd", "args", "env", "entry", "revision", "breakpoints"}:
        raise Refused("Scénario LLDB incorrect.")
    cfg = project_file(root, ".zed/debug.json")
    with os.fdopen(os.open(cfg, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
        data = f.read(131073)
    if len(data) > 131072 or hashlib.sha256(data).hexdigest() != req["revision"]:
        raise Refused("Actualisez les scénarios. Le fichier .zed/debug.json a changé.")
    program = project_file(root, req["program"])
    if not os.access(program, os.X_OK):
        raise Refused("Compilez le programme sur le Mac avec les symboles de débogage.")
    cwd = project_file(root, req["cwd"], True)
    args, env = req["args"], req["env"]
    if (not isinstance(args, list) or not isinstance(env, dict) or not isinstance(req["entry"], bool)
            or not all(isinstance(s, str) and "\0" not in s for s in [*args, *env.values()])
            or any(not k or "=" in k or "\0" in k for k in env)):
        raise Refused("Arguments ou environnement incorrects.")
    def expand(s):
        return s.replace("${ZED_WORKTREE_ROOT}", str(root)).replace("$ZED_WORKTREE_ROOT", str(root))

    return dict(program=str(program), cwd=str(cwd), args=[expand(s) for s in args],
                env={k: expand(v) for k, v in env.items()}, stopOnEntry=req["entry"],
                runInTerminal=False), program.stat()


def breakpoints(root, spec):
    if not isinstance(spec, dict) or len(spec) > 32:
        raise Refused("Maximum de 32 fichiers avec points d’arrêt.")
    result = {}
    for path, lines in spec.items():
        if not isinstance(lines, list) or len(lines) > 128 or not all(
                type(line) is int and 1 <= line <= 2000000 for line in lines):
            raise Refused("Points d’arrêt incorrects.")
        result[str(project_file(root, path))] = sorted(set(lines))
    return result


async def adapter_path():
    child = await asyncio.create_subprocess_exec(
        "/usr/bin/xcrun", "--find", "lldb-dap", stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL)
    out, _ = await child.communicate()
    if child.returncode:
        raise Refused("Installez LLDB DAP avec Xcode sur le Mac.")
    return out.decode().strip()


class Adapter:
    def __init__(self, process):
        self.process = process
        self.seq = 0
        self.pending = {}
        self.events = asyncio.Queue(512)
        self.reader = asyncio.create_task(self.read())

    async def write(self, payload):
        self.seq += 1
        data = json.dumps(dict(payload, seq=self.seq)).encode()
        self.process.stdin.write(f"Content-Length: {len(data)}\r\n\r\n".encode() + data)
        await self.process.stdin.drain()

    async def request(self, name, **args):
        future = asyncio.get_running_loop().create_future()
        seq = self.seq + 1
        self.pending[seq] = future
        try:
            async with asyncio.timeout(15):
                await self.write(dict(type="request", command=name, arguments=args))
                message = await future
                if not message.get("success"):
                    detail = message.get("message", "Requête refusée")
                    raise Refused(f"LLDB · {name} · {detail[:500]}")
                return message.get("body") or {}
        finally:
            self.pending.pop(seq, None)

    async def read(self):
        try:
            while True:
                headers = await self.process.stdout.readuntil(b"\r\n\r\n")
                size = int(next(h.split(b":", 1)[1] for h in headers.splitlines()
                                if h.lower().startswith(b"content-length:")))
                if not 0 < size <= 4 * 1024 * 1024:
                    raise ValueError("DAP size")
                packet = json.loads(await self.process.stdout.readexactly(size))
                if packet["type"] == "response":
                    future = self.pending.get(packet["request_seq"])
                    if future is not None and not future.done():
                        future.set_result(packet)
                elif packet["type"] == "request":
                    await self.write(dict(type="response", command=packet["command"],
                                          request_seq=packet["seq"], success=False))
                elif packet["type"] == "event" and packet["event"] in {
                        "initialized", "stopped", "output", "exited", "terminated"}:
                    self.events.put_nowait((packet["event"], packet.get("body") or {}))
        except (ValueError, KeyError, RuntimeError, OSError, asyncio.QueueFull, asyncio.IncompleteReadError):
            for future in list(self.pending.values()):
                if not future.done():
                    future.set_exception(Refused("Connexion LLDB interrompue."))
            if self.events.full():
                self.events.get_nowait()
            self.events.put_nowait(("closed", {}))

    async def close(self):
        if self.process.returncode is None and not self.reader.done():
            with contextlib.suppress(Exception):
                async with asyncio.timeout(2):
                    await self.request("disconnect", terminateDebuggee=True)
        self.reader.cancel()
        await asyncio.gather(self.reader, return_exceptions=True)
        if self.process.returncode is None:
            await stop_group(self.process)

    async def initialize(self, config, points):
        await self.request("initialize", clientID="zed-duo", adapterID="lldb",
                           linesStartAt1=True, columnsStartAt1=True, pathFormat="path",
                           supportsRunInTerminalRequest=False, supportsVariableType=True)
        launch = asyncio.create_task(self.request("launch", **config))
        saved = []
        try:
            async with asyncio.timeout(18):
                while True:
                    if launch.done():
                        launch.result()
                    try:
                        event, body = await asyncio.wait_for(self.events.get(), .25)
                    except TimeoutError:
                        continue
                    if event == "initialized":
                        break
                    if event == "closed":
                        raise Refused("Adaptateur LLDB fermé.")
                    saved.append((event, body))
                await self.set_points(points, {})
                await self.request("configurationDone")
                await launch
            return saved
        finally:
            launch.cancel()
            await asyncio.gather(launch, return_exceptions=True)

    async def set_points(self, points, previous):
        for path in sorted(points.keys() | previous.keys()):
            lines = points.get(path, [])
            reply = await self.request("setBreakpoints", source={"path": path},
                                       breakpoints=[dict(line=n) for n in lines])
            actual = reply.get("breakpoints", [])
            if len(actual) != len(lines) or any(not b.get("verified") for b in actual):
                raise Refused(f"Point non vérifié dans {Path(path).name}. Vérifiez les symboles et les lignes.")


def compact(value, limit=240):
    return str(value)[:limit]


class Session:
    def __init__(self, adapter, root, points, send):
        self.dap, self.root, self.points, self.send = adapter, root, points, send
        self.epoch = 0
        self.thread = None
        self.threads = {}
        self.frames = {}
        self.frame = None
        self.refs = set()
        self.output_left = 512 * 1024

    async def stack(self):
        stack = await self.dap.request("stackTrace", threadId=self.thread, startFrame=0, levels=64)
        self.frames = {}
        for f in stack.get("stackFrames", [])[:64]:
            source = (f.get("source") or {}).get("path")
            path = ""
            if source:
                try:
                    path = str(project_file(self.root, source).relative_to(self.root))
                except (Refused, OSError):
                    pass
            self.frames[f["id"]] = dict(id=f["id"], name=compact(f["name"]), path=path,
                                         line=max(1, f["line"]), column=max(1, f["column"]))
        if not self.frames:
            raise Refused("LLDB n’a fourni aucune pile.")
        self.frame = next(iter(self.frames))

    async def variables(self, ref):
        result = await self.dap.request("variables", variablesReference=ref, start=0, count=96)
        values = []
        for v in result.get("variables", [])[:96]:
            child = v.get("variablesReference", 0)
            if child:
                self.refs.add(child)
            values.append(dict(name=compact(v["name"]), value=compact(v.get("value", ""), 512),
                               type=compact(v.get("type", "")), ref=child))
        return values

    async def snapshot(self):
        self.refs.clear()
        scopes = await self.dap.request("scopes", frameId=self.frame)
        locals_ = next((s for s in scopes.get("scopes", [])
                        if s.get("presentationHint") == "locals" or s["name"].lower() == "locals"), None)
        values = await self.variables(locals_["variablesReference"]) if locals_ else []
        await self.send(dict(kind="snapshot", epoch=self.epoch, reason=self.reason,
                             thread=self.thread, frame=self.frame, frames=list(self.frames.values()),
                             threads=[dict(id=k, name=v) for k, v in self.threads.items()],
                             variables=values))

    async def event(self, event, body):
        if event == "stopped":
            self.epoch += 1
            reply = await self.dap.request("threads")
            self.threads = {t["id"]: compact(t["name"]) for t in reply["threads"][:128]}
            self.thread = body.get("threadId") or next(iter(self.threads), None)
            if not self.thread:
                raise Refused("Aucun fil d’exécution disponible.")
            self.reason = compact(body.get("reason", "pause"))
            await self.stack()
            await self.snapshot()
        elif event == "output" and self.output_left:
            output = body.get("output", "")[:self.output_left]
            self.output_left -= len(output)
            await self.send(dict(kind="output", text=output))
        elif event == "exited":
            await self.send(dict(kind="finished", code=body["exitCode"]))
            return True
        elif event in ("terminated", "closed"):
            raise Refused("Session LLDB terminée sans code de sortie.")
        return False

    async def control(self, cmd):
        if not isinstance(cmd, dict):
            raise Refused("Commande incorrecte.")
        op = cmd.get("op")
        if op == "stop":
            return True
        if cmd.get("epoch") != self.epoch:
            await self.send(dict(kind="notice", text="La session a avancé. Opération ignorée."))
            return False
        key = cmd.get("id")
        if op == "points":
            points = breakpoints(self.root, cmd["points"])
            await self.dap.set_points(points, self.points)
            self.points = points
            await self.send(dict(kind="updated"))
        elif op == "pause" and self.thread is None:
            threads = (await self.dap.request("threads"))["threads"]
            if threads:
                await self.dap.request("pause", threadId=threads[0]["id"])
        elif self.thread is None:
            await self.send(dict(kind="notice", text="Le programme est en cours."))
        elif op in ("continue", "next", "stepIn", "stepOut"):
            await self.dap.request(op, threadId=self.thread)
            self.thread = None
            self.refs.clear()
            await self.send(dict(kind="running"))
        elif op == "frame" and key in self.frames:
            self.frame = key
            await self.snapshot()
        elif op == "thread" and key in self.threads:
            self.thread = key
            await self.stack()
            await self.snapshot()
        elif op == "children" and key in self.refs:
            await self.send(dict(kind="children", ref=key, variables=await self.variables(key)))
        else:
            raise Refused("Commande inconnue ou sélection périmée.")
        return False


async def read_frame(reader):
    size = int.from_bytes(await reader.readexactly(4), "big")
    if not 0 < size <= 65536:
        raise Refused("Requête de débogage trop longue.")
    return json.loads(await reader.readexactly(size))


async def session(root, identity, req, approve, send, controls):
    # LLDB reports canonical source paths, including /private/var on macOS.
    root = root.resolve(strict=True)
    config, before = validate(root, identity, req)
    points = breakpoints(root, req["breakpoints"])
    await send(dict(kind="pending"))
    async with asyncio.timeout(90):
        if not await approve(dict(adapter="LLDB", **config)):
            raise Refused("Débogage refusé sur le Mac.")
    exe = await adapter_path()
    current, after = validate(root, identity, req)
    if current != config or not os.path.samestat(before, after) or before.st_mtime_ns != after.st_mtime_ns:
        raise Refused("Programme modifié pendant la confirmation.")
    child = asyncio.create_task(asyncio.create_subprocess_exec(
        exe, cwd=root, env={"HOME": "/var/empty", "PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8"},
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL, start_new_session=True))
    try:
        dap = Adapter(await asyncio.shield(child))
    except asyncio.CancelledError:
        await Adapter(await child).close()
        raise
    workers = []
    try:
        state = Session(dap, root, points, send)
        saved = await dap.initialize(config, points)
        await send(dict(kind="running"))
        for event in saved:
            if await state.event(*event):
                return
        workers = [asyncio.create_task(q.get()) for q in (dap.events, controls)]
        while True:
            done, _ = await asyncio.wait(workers, return_when=asyncio.FIRST_COMPLETED)
            if workers[0] in done:
                if await state.event(*workers[0].result()):
                    return
                workers[0] = asyncio.create_task(dap.events.get())
            if workers[1] in done:
                if await state.control(workers[1].result()):
                    return
                workers[1] = asyncio.create_task(controls.get())
    finally:
        for worker in workers:
            worker.cancel()
        cleanup = asyncio.create_task(dap.close())
        try:
            await asyncio.gather(*workers, return_exceptions=True)
            await asyncio.shield(cleanup)
        except asyncio.CancelledError:
            await cleanup
            raise


async def serve(process, root, identity, lock, approve):
    async def send(frame):
        data = json.dumps(frame, ensure_ascii=False).encode()
        process.stdout.write(len(data).to_bytes(4, "big") + data)
        await process.stdout.drain()

    async def receive(queue):
        while True:
            packet = await read_frame(process.stdin)
            if isinstance(packet, dict) and packet.get("op") == "stop":
                return
            queue.put_nowait(packet)

    async def handle():
        async with asyncio.timeout(10):
            req = await read_frame(process.stdin)
        if lock.locked():
            raise Refused("Une tâche ou une session est déjà active sur ce Mac.")
        async with lock, asyncio.timeout(1800):
            controls = asyncio.Queue(32)
            worker = asyncio.create_task(session(root, identity, req, approve, send, controls))
            reader = asyncio.create_task(receive(controls))
            try:
                done, _ = await asyncio.wait([worker, reader], return_when=asyncio.FIRST_COMPLETED)
                if worker in done:
                    return worker.result()
                reader.result()
                return "stop"
            finally:
                for job in (reader, worker):
                    job.cancel()
                await asyncio.gather(reader, worker, return_exceptions=True)

    try:
        if await handle() == "stop":
            await send(dict(kind="stopped"))
    except Refused as exc:
        await send(dict(kind="error", text=str(exc)))
    except asyncio.IncompleteReadError:
        pass
    except TimeoutError:
        await send(dict(kind="error", text="Délai LLDB dépassé."))
    except (ValueError, KeyError, TypeError, OSError, RecursionError, asyncio.QueueFull):
        await send(dict(kind="error", text="Vérifiez le binaire, les sources et la configuration LLDB."))
    finally:
        process.exit(0)
