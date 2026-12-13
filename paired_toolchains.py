"""Identify project Python environments without starting their interpreters."""
import asyncio
from contextlib import contextmanager, ExitStack
import hashlib
import json
import os
from pathlib import Path
import re
import stat


class Invalid(Exception):
    pass


DIRECTORY = os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW
READ = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK


def relative(value):
    if (not isinstance(value, str) or not value or len(value) > 1024
            or any(ord(c) < 32 or ord(c) == 127 for c in value)):
        raise Invalid("Chemin d’environnement invalide.")
    path = Path(value)
    if path.name in ("python", "python3") and path.parent.name == "bin":
        path = path.parent.parent
    if (path.is_absolute() or not path.parts or len(path.parts) > 12
            or any(p in ("..", ".git") or ":" in p for p in path.parts)):
        raise Invalid("Indiquez un environnement du projet.")
    return path


@contextmanager
def directory(parent, *parts):
    with ExitStack() as stack:
        for part in parts:
            parent = os.open(part, DIRECTORY, dir_fd=parent)
            stack.callback(os.close, parent)
        yield parent


def regular(parent, name, limit):
    with os.fdopen(os.open(name, READ, dir_fd=parent), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
            raise Invalid("Fichier Python incompatible.")
        data = stream.read(limit + 1)
        if len(data) != info.st_size or os.fstat(stream.fileno()).st_ctime_ns != info.st_ctime_ns:
            raise Invalid("Fichier Python modifié pendant la lecture.")
        return data


@contextmanager
def inspect(root, identity, value):
    path = relative(value)
    try:
        with directory(None, root) as project, directory(project, *path.parts) as env:
            if not os.path.samestat(identity, os.fstat(project)):
                raise Invalid("Le dossier Ce Mac a changé.")
            cfg = regular(env, "pyvenv.cfg", 32768)
            version = re.search(rb"(?m)^(?:version|version_info)\s*=\s*(3\.\d+)\b", cfg)
            if not version:
                raise Invalid("Version Python absente de pyvenv.cfg.")
            version = version[1].decode()
            with directory(env, "bin") as scripts:
                # A normal venv often uses a symlink. Never follow it for discovery or analysis.
                exe = os.stat("python", dir_fd=scripts, follow_symlinks=False)
                if not (stat.S_ISLNK(exe.st_mode) or stat.S_ISREG(exe.st_mode) and exe.st_mode & 0o111):
                    raise Invalid("Interpréteur Python absent.")
            with directory(env, "lib", "python" + version, "site-packages") as packages:
                fingerprint = hashlib.sha256(cfg)
                for info in (identity, os.fstat(env), exe, os.fstat(packages)):
                    fingerprint.update(f":{info.st_dev}:{info.st_ino}:{info.st_birthtime}".encode())
                fingerprint.update(str(exe.st_ctime_ns).encode())
                yield dict(directory=str(path), version=version, revision=fingerprint.hexdigest()), packages
    except (OSError, UnicodeError) as error:
        raise Invalid("Environnement Python introuvable. Actualisez la sélection.") from error


def catalog(root, identity, request):
    if not isinstance(request, dict) or set(request) - {"add", "selected", "custom"}:
        raise Invalid("Demande de sélection invalide.")
    if "add" in request:
        with inspect(root, identity, request["add"]) as (entry, _):
            return [entry]
    names = [".venv", "venv", "env", ".env"]
    with directory(None, root) as project:
        if not os.path.samestat(identity, os.fstat(project)):
            raise Invalid("Le dossier Ce Mac a changé.")
        for folder in (".venvs", "envs", ".tox"):
            try:
                with directory(project, folder) as fd, os.scandir(fd) as entries:
                    for i, item in enumerate(entries):
                        if i >= 128:
                            break
                        if item.is_dir(follow_symlinks=False):
                            names.append(f"{folder}/{item.name}")
            except OSError:
                continue
    custom = request.get("custom", [])
    if not isinstance(custom, list) or len(custom) > 16:
        raise Invalid("Liste d’environnements invalide.")
    names = [str(relative(item)) for item in custom] + names
    if request.get("selected"):
        names.insert(0, str(relative(request["selected"])))
    found = []
    for name in dict.fromkeys(names):
        try:
            with inspect(root, identity, name) as (entry, _):
                found.append(entry)
                if len(found) == 64:
                    break
        except Invalid:
            continue
    return sorted(found, key=lambda e: e["directory"].casefold())


@contextmanager
def selected(root, identity, selection):
    if not isinstance(selection, dict):
        raise Invalid("Environnement Python invalide.")
    with inspect(root, identity, selection.get("directory")) as (entry, packages):
        if entry != selection:
            raise Invalid("Environnement Python remplacé. Sélectionnez-le à nouveau.")
        yield packages


def task_environment(root, identity, selection, overrides):
    with selected(root, identity, selection):
        env = root / relative(selection["directory"])
        base = overrides.get("PATH", os.environ.get("PATH", os.defpath))
        return {**overrides, "VIRTUAL_ENV": str(env), "PATH": str(env / "bin") + ":" + base,
                "ZED_CUSTOM_PYTHON_ACTIVE_ZED_TOOLCHAIN": str(env / "bin/python")}


def dependencies(root, identity, selection):
    # Transfer plain Python files to the private Pyright workspace. Never load .pth,
    # user configuration, native modules, editable-install hooks or symlinks.
    files = {}
    remaining = 48 * 1024 * 1024
    visited = 0
    with selected(root, identity, selection) as fd:
        for folder, dirs, names, parent in os.fwalk(".", dir_fd=fd):
            visited += len(dirs) + len(names)
            if visited > 25000 or len(Path(folder).parts) > 48:
                raise Invalid("Environnement trop grand pour l’analyse.")
            dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__"]
            for name in names:
                if not (name.endswith((".py", ".pyi")) or name == "py.typed"):
                    continue
                info = os.stat(name, dir_fd=parent, follow_symlinks=False)
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    continue
                if len(files) >= 4096 or info.st_size > min(remaining, 4 * 1024 * 1024):
                    raise Invalid("Environnement trop grand pour l’analyse.")
                data = regular(parent, name, info.st_size)
                files[Path(folder) / name] = data
                remaining -= len(data)
    return selection["version"], files


async def serve(process, root, identity):
    try:
        async with asyncio.timeout(8):
            size = int.from_bytes(await process.stdin.readexactly(4), "big")
            if not 0 < size <= 8192:
                raise Invalid("Chemin trop long.")
            request = json.loads(await process.stdin.readexactly(size))
            reply = {"Ok": await asyncio.to_thread(catalog, root, identity, request)}
    except Invalid as error:
        reply = {"Err": str(error)}
    except (ValueError, OSError, RecursionError, asyncio.IncompleteReadError):
        reply = {"Err": "Impossible de lire les environnements du Mac."}
    data = json.dumps(reply).encode()
    process.stdout.write(len(data).to_bytes(4, "big") + data)
    process.exit(0)
