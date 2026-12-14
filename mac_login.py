"""Loopback SFTP for one simulator and a disposable copy of a Zed crate."""
import asyncio
from contextlib import ExitStack, contextmanager
import ctypes
import errno
import stat
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time
from tempfile import TemporaryDirectory
import asyncssh
import paired_lsp
import paired_tasks
import paired_debug
import paired_repl
import paired_toolchains
from import_hosts import app_data, save

BASE = Path(__file__).resolve().parent
TTL = 3600
MAX_ENTRIES = 512
STAGING = re.compile(rb"\.zed-[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)

DIRECTORY = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def components(path):
    parts = [part for part in path.split(b"/") if part not in (b"", b".")]
    if b".." in parts or b"\0" in path or any(part.lower() == b".git" for part in parts):
        raise asyncssh.SFTPPermissionDenied("Invalid project path")
    return parts


def check_file(info):
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise asyncssh.SFTPPermissionDenied("No links or special files")
    return info


def metadata(parent, name):
    info = os.stat(name, dir_fd=parent, follow_symlinks=False)
    return info if stat.S_ISDIR(info.st_mode) else check_file(info)


METADATA_ERROR = "Métadonnées non conservées. Utilisez Enregistrer sous…"
UF_TRACKED = 0x40
LIBC = ctypes.CDLL(None, use_errno=True)
LIBC.acl_get_fd_np.restype = ctypes.c_void_p
LIBC.flistxattr.restype = LIBC.fgetxattr.restype = ctypes.c_ssize_t


def require_plain_permissions(fd):
    # Replacing a file with an inherited ACL can silently change access.
    acl = LIBC.acl_get_fd_np(fd, 0x100)  # ACL_TYPE_EXTENDED
    if acl:
        LIBC.acl_free(ctypes.c_void_p(acl))
        raise asyncssh.SFTPFailure(METADATA_ERROR)
    if ctypes.get_errno() != errno.ENOENT:
        raise asyncssh.SFTPFailure(METADATA_ERROR)


def preserve_attributes(original, stage):
    require_plain_permissions(original)
    require_plain_permissions(stage)
    remaining = 2 * 1024 * 1024
    length = LIBC.flistxattr(original, None, 0, 0)
    if not 0 <= length <= remaining:
        raise asyncssh.SFTPFailure(METADATA_ERROR)
    names = ctypes.create_string_buffer(length)
    if LIBC.flistxattr(original, names, length, 0) != length:
        raise asyncssh.SFTPFailure(METADATA_ERROR)
    for name in names.raw.split(b"\0")[:-1]:
        size = LIBC.fgetxattr(original, name, None, 0, 0, 0)
        if not 0 <= size <= remaining:
            raise asyncssh.SFTPFailure(METADATA_ERROR)
        remaining -= size
        value = ctypes.create_string_buffer(size)
        if LIBC.fgetxattr(original, name, value, size, 0, 0) != size:
            raise asyncssh.SFTPFailure(METADATA_ERROR)
        # macOS may already have assigned protected attributes to the stage.
        if attribute_matches(stage, name, value):
            continue
        if (LIBC.fsetxattr(stage, name, value, size, 0, 0)
                or not attribute_matches(stage, name, value)):
            raise asyncssh.SFTPFailure(METADATA_ERROR)


def attribute_matches(fd, name, value):
    size = len(value)
    copied = ctypes.create_string_buffer(size)
    return (LIBC.fgetxattr(fd, name, None, 0, 0, 0) == size
            and LIBC.fgetxattr(fd, name, copied, size, 0, 0) == size
            and copied.raw == value.raw)


@contextmanager
def document(parent, name, expected):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    try:
        actual = check_file(os.fstat(fd))
        if not os.path.samestat(actual, expected) or actual.st_ctime_ns != expected.st_ctime_ns:
            raise asyncssh.SFTPFailure(METADATA_ERROR)
        yield fd
    finally:
        os.close(fd)


def check_capacity(parent):
    with os.scandir(parent) as entries:
        for count, _ in enumerate(entries, 1):
            if count >= MAX_ENTRIES:
                raise asyncssh.SFTPFailure(f"Limite de {MAX_ENTRIES} entrées atteinte")


class Files(asyncssh.SFTPServer):
    def __init__(self, channel, root, identity):
        super().__init__(channel)
        self.root = os.open(root, DIRECTORY)
        if project_id(identity) != project_id(os.fstat(self.root)):
            os.close(self.root)
            raise asyncssh.SFTPPermissionDenied("Project changed")

    def exit(self):
        os.close(self.root)

    def map_path(self, path):
        # Never let inherited operations reopen a validated path by name.
        raise asyncssh.SFTPPermissionDenied("Unsupported project operation")

    @contextmanager
    def parent(self, path):
        expected = None
        if path.startswith(b"//"):
            expected, _, path = path[2:].partition(b"/")
        parts = components(path)
        name = parts.pop() if parts else b"."
        directory = os.dup(self.root)
        try:
            for part in parts:
                child = os.open(part, DIRECTORY, dir_fd=directory)
                os.close(directory)
                directory = child
            if expected is not None:
                folder, sep, version = expected.partition(b":")
                if folder != project_id(os.fstat(directory)).encode("ascii"):
                    raise asyncssh.SFTPPermissionDenied("Le dossier du fichier a changé. Enregistrez une copie.")
                if sep and version != entry_version(metadata(directory, name)):
                    raise asyncssh.SFTPPermissionDenied("L’entrée a changé. Actualisez le dossier.")
            yield directory, name
        finally:
            os.close(directory)

    def open(self, path, pflags, attrs):
        reading = pflags & asyncssh.FXF_READ
        writing = pflags & asyncssh.FXF_WRITE
        flags = os.O_RDWR if reading and writing else os.O_WRONLY if writing else os.O_RDONLY
        for request, flag in ((asyncssh.FXF_CREAT, os.O_CREAT),
                              (asyncssh.FXF_EXCL, os.O_EXCL),
                              (asyncssh.FXF_APPEND, os.O_APPEND)):
            if pflags & request:
                flags |= flag
        with self.parent(path) as (parent, name):
            # Saves and rescue copies use exclusive staging even at capacity.
            if flags & os.O_CREAT and not (flags & os.O_EXCL and STAGING.fullmatch(name)):
                try:
                    metadata(parent, name)
                except FileNotFoundError:
                    check_capacity(parent)
            descriptor = os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600, dir_fd=parent)
        try:
            # O_TRUNC would modify a hard-linked target before fstat can reject it.
            check_file(os.fstat(descriptor))
            if pflags & asyncssh.FXF_TRUNC:
                os.ftruncate(descriptor, 0)
            mode = "r+b" if reading and writing else "wb" if writing else "rb"
            return os.fdopen(descriptor, mode, buffering=0)
        except BaseException:
            os.close(descriptor)
            raise

    def read(self, file_obj, offset, size):
        check_file(os.fstat(file_obj.fileno()))
        return super().read(file_obj, offset, size)

    def write(self, file_obj, offset, data):
        check_file(os.fstat(file_obj.fileno()))
        return super().write(file_obj, offset, data)

    def fsetstat(self, file_obj, attrs):
        check_file(os.fstat(file_obj.fileno()))
        return super().fsetstat(file_obj, attrs)

    def stat(self, path):
        with self.parent(path) as (parent, name):
            return metadata(parent, name)

    lstat = stat

    def realpath(self, path):
        # A paired client resolves //current/path to //parent-id/path, even
        # before creating the leaf. Recheck that ID on each open directory
        # descriptor, including both sides of a rename after a renewal.
        if path.startswith(b"//rename/"):
            relative = path.removeprefix(b"//rename/")
            with self.parent(relative) as (parent, name):
                folder = project_id(os.fstat(parent)).encode("ascii")
                version = entry_version(metadata(parent, name))
            return b"//" + folder + b":" + version + b"/" + b"/".join(components(relative))
        if path.startswith(b"//current/"):
            relative = path.removeprefix(b"//current/")
            with self.parent(relative) as (parent, _):
                identity = project_id(os.fstat(parent)).encode("ascii")
            return b"//" + identity + b"/" + b"/".join(components(relative))
        self.stat(path)
        return (b"//" if path.startswith(b"//") else b"/") + b"/".join(components(path))

    async def scandir(self, path):
        # Normal browsing hides forbidden entries. A recursive copy must
        # report them instead of silently publishing an incomplete folder.
        strict = path.startswith(b"//copy-tree/")
        if strict:
            path = path.removeprefix(b"//copy-tree/")
        with self.parent(path) as (parent, name):
            directory = os.open(name, DIRECTORY, dir_fd=parent)
        try:
            with os.scandir(directory) as entries:
                for count, entry in enumerate(entries, 1):
                    if count > MAX_ENTRIES:
                        raise asyncssh.SFTPFailure(f"Dossier trop volumineux (limite de {MAX_ENTRIES} entrées)")
                    if entry.name.lower() == ".git":
                        if strict:
                            raise asyncssh.SFTPPermissionDenied("Copie d’un dépôt imbriqué refusée")
                        continue
                    try:
                        info = metadata(directory, entry.name)
                    except (FileNotFoundError, asyncssh.SFTPPermissionDenied):
                        if strict:
                            raise asyncssh.SFTPPermissionDenied("Copie incomplète refusée")
                        continue
                    yield asyncssh.SFTPName(os.fsencode(entry.name),
                                            attrs=asyncssh.SFTPAttrs.from_local(info))
        finally:
            os.close(directory)

    def mkdir(self, path, attrs):
        with self.parent(path) as (parent, name):
            check_capacity(parent)
            os.mkdir(name, 0o700, dir_fd=parent)

    def rmdir(self, path):
        with self.parent(path) as (parent, name):
            os.rmdir(name, dir_fd=parent)

    def remove(self, path):
        with self.parent(path) as (parent, name):
            metadata(parent, name)
            os.unlink(name, dir_fd=parent)

    def move(self, oldpath, newpath, replace):
        with self.parent(oldpath) as (source, old), self.parent(newpath) as (target, new):
            staged = metadata(source, old)
            if replace:
                original = metadata(target, new)
                if not original.st_mode & stat.S_IWUSR:
                    raise asyncssh.SFTPPermissionDenied(
                        "Fichier en lecture seule. Utilisez Enregistrer sous…")
                # Darwin transfers the tracked document ID during atomic replacement.
                if (original.st_mode & 0o7000 or original.st_flags & ~UF_TRACKED
                        or original.st_mode != staged.st_mode
                        or original.st_uid != staged.st_uid or original.st_gid != staged.st_gid):
                    raise asyncssh.SFTPFailure(METADATA_ERROR)
                with document(target, new, original) as current, document(source, old, staged) as stage:
                    preserve_attributes(current, stage)
                    latest = metadata(target, new)
                    published = metadata(source, old)
                    if (not os.path.samestat(original, latest)
                            or latest.st_ctime_ns != original.st_ctime_ns
                            or not os.path.samestat(staged, published)
                            or published.st_mode != staged.st_mode):
                        raise asyncssh.SFTPFailure(METADATA_ERROR)
                    os.replace(old, new, src_dir_fd=source, dst_dir_fd=target)
            else:
                # macOS renameatx_np with RENAME_EXCL preserves SFTP v3 no-clobber semantics.
                if LIBC.renameatx_np(source, old, target, new, 0x00000004):
                    error = ctypes.get_errno()
                    raise OSError(error, os.strerror(error))

    def rename(self, oldpath, newpath):
        self.move(oldpath, newpath, False)

    def posix_rename(self, oldpath, newpath):
        self.move(oldpath, newpath, True)

    def symlink(self, *args):
        raise asyncssh.SFTPPermissionDenied("No links")

    link = symlink


def entry_version(info):
    # The same entry must remain recognizable after a rename (ctime changes).
    return project_id(info).encode("ascii")


def project_id(identity):
    # Bind renewals to the directory itself without exporting its path or
    # placing a marker in the project served over SFTP.
    key = f"{identity.st_dev}:{identity.st_ino}:{identity.st_birthtime}"
    return hashlib.sha256(key.encode("ascii")).hexdigest()


def navigation_sources(root, identity, server, buffers, toolchain=None):
    # Only ordinary sources cross into the private language-server workspace.
    # Do not let a project choose an executable, compiler plugin or settings file.
    sources = {}
    manifests = {}
    total = 0
    visited = 0
    descriptor = os.open(root, DIRECTORY)
    try:
        if project_id(os.fstat(descriptor)) != project_id(identity):
            raise paired_lsp.NavigationError("Le dossier Ce Mac a changé.")
        def fail(error):
            raise error
        for folder, dirs, names, parent in os.fwalk(".", dir_fd=descriptor, onerror=fail):
            visited += len(dirs) + len(names)
            if visited > 10000:
                raise paired_lsp.NavigationError("Trop de fichiers pour la navigation.")
            dirs[:] = [name for name in dirs if not name.startswith(".") and
                       name not in ("node_modules", "__pycache__", "target", "venv")]
            if "pyvenv.cfg" in names:
                dirs.clear()
                continue
            for name in names:
                manifest = server == "rust-analyzer" and name == "Cargo.toml"
                if name.startswith(".") or (not manifest and paired_lsp.family(name) != server):
                    continue
                path = (Path(folder) / name).as_posix()
                expected = os.stat(name, dir_fd=parent, follow_symlinks=False)
                if not stat.S_ISREG(expected.st_mode) or expected.st_nlink != 1:
                    continue
                if len(sources) >= 1000 or expected.st_size > 2 * 1024 * 1024:
                    raise paired_lsp.NavigationError("Projet trop grand pour la navigation.")
                if manifest and expected.st_size > 128 * 1024:
                    continue
                if not manifest and path in buffers:
                    text = buffers[path]
                else:
                    with document(parent, name, expected) as fd:
                        with os.fdopen(fd, "rb", closefd=False) as file:
                            text = file.read(expected.st_size + 1).decode("utf-8")
                        if os.fstat(fd).st_ctime_ns != expected.st_ctime_ns:
                            raise paired_lsp.NavigationError("Source modifiée pendant la lecture.")
                total += len(text.encode())
                if total > 16 * 1024 * 1024:
                    raise paired_lsp.NavigationError("Projet trop grand pour la navigation.")
                if manifest:
                    manifests[Path(folder)] = text
                    continue
                sources[path] = text.replace("\r\n", "\n").replace("\r", "\n")
    except asyncssh.Error as error:
        raise paired_lsp.NavigationError("Source indisponible.") from error
    finally:
        os.close(descriptor)
    if not buffers.keys() <= sources.keys():
        raise paired_lsp.NavigationError("Un onglet est absent du projet ou exclu de l’analyse.")
    if toolchain is not None:
        return sources, manifests, paired_toolchains.dependencies(root, identity, toolchain)
    return sources, manifests


def trash_request(root, identity, base, query):
    """Move a single bound entry outside the worktree. No unlink fallback."""
    scope = project_id(identity)
    if base is None or base.resolve().is_relative_to(root.resolve()) or root.resolve().is_relative_to(base.resolve()):
        raise ValueError("Emplacement de corbeille indisponible")
    base.mkdir(mode=0o700, parents=True, exist_ok=True)
    with ExitStack() as stack:
        def directory(name, parent=None):
            fd = os.open(name, DIRECTORY, dir_fd=parent)
            stack.callback(os.close, fd)
            info = os.fstat(fd)
            if info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise ValueError("Corbeille non privée")
            return fd
        def read_record(fd):
            doc = os.open("record", os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=fd)
            with os.fdopen(doc, "rb") as stream:
                check_file(os.fstat(doc))
                return json.loads(stream.read(16385))
        container = directory(base)
        try:
            os.mkdir(scope, mode=0o700, dir_fd=container)
        except FileExistsError:
            pass
        vault = directory(scope, container)
        files = Files(None, root, identity)
        stack.callback(files.exit)
        pattern = r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"
        if query == "List":
            records = []
            for key in os.listdir(vault):
                if re.fullmatch(pattern, key):
                    slot = os.open(key, DIRECTORY, dir_fd=vault)
                    try:
                        info = metadata(slot, b"item")
                        record = read_record(slot)
                        if record["id"] == key and record["entry"] == project_id(info):
                            records.append(record)
                    except FileNotFoundError:
                        pass  # interrupted before the move, or already restored
                    finally:
                        os.close(slot)
            return records
        if not isinstance(query, dict) or len(query) != 1:
            raise ValueError()
        op, item = next(iter(query.items()))
        if op not in ("Put", "Restore") or not isinstance(item, dict):
            raise ValueError()
        key, path = item["id"], item["path"].encode()
        if (not re.fullmatch(pattern, key) or b"/".join(components(path)) != path or not path
                or type(item["folder"]) is not bool or type(item["timestamp"]) is not int
                or any(STAGING.fullmatch(part) or part.lower() == b".ds_store" or len(part) > 200
                       or b"\\" in part or any(byte < 32 for byte in part) for part in components(path))):
            raise ValueError()
        with files.parent(path) as (parent, name):
            if item["parent"] != project_id(os.fstat(parent)):
                raise ValueError()
            if op == "Put":
                os.mkdir(key, mode=0o700, dir_fd=vault)
                slot = directory(key, vault)
                record = os.open("record", os.O_CREAT | os.O_WRONLY | os.O_EXCL, 0o600, dir_fd=slot)
                with os.fdopen(record, "wb") as stream:
                    stream.write(json.dumps(item, ensure_ascii=False).encode())
                    stream.flush()
                    os.fsync(stream.fileno())
                source, old, target, new = parent, name, slot, b"item"
            else:
                slot = directory(key, vault)
                if read_record(slot) != item:
                    raise ValueError()
                check_capacity(parent)
                source, old, target, new = slot, b"item", parent, name
            info = metadata(source, old)
            if item["entry"] != project_id(info) or stat.S_ISDIR(info.st_mode) != item["folder"]:
                raise ValueError()
            if LIBC.renameatx_np(source, old, target, new, 4):
                if ctypes.get_errno() == errno.EEXIST:
                    raise FileExistsError()
                raise OSError()
            if op == "Restore":
                try:
                    os.unlink("record", dir_fd=slot)
                    os.rmdir(key, dir_fd=vault)
                except OSError:
                    pass  # the file itself has already been restored
    return []


async def serve_trash(process, root, identity, base, lock):
    try:
        async with asyncio.timeout(12), lock:
            size = int.from_bytes(await process.stdin.readexactly(4), "big")
            if not 0 < size <= 16384:
                raise ValueError()
            request = json.loads(await process.stdin.readexactly(size))
            records = trash_request(root, identity, base, request)
            output = json.dumps({"Ok": records}, ensure_ascii=False).encode()
    except FileExistsError:
        output = json.dumps({"Err": "Ce nom existe déjà. Déplacez le fichier homonyme avant de restaurer."}).encode()
    except (OSError, ValueError, TypeError, KeyError, AttributeError, asyncssh.Error, asyncio.IncompleteReadError):
        output = json.dumps({"Err": "Corbeille indisponible ou entrée modifiée. Vérifiez le dossier sur le Mac."}).encode()
    process.stdout.write(len(output).to_bytes(4, "big") + output)
    process.exit(0)


async def start(root, allowed, host, identity=None, trash_root=None, *, task_approval=None, debug_approval=None, repl_approval=None):
    if identity is None:
        identity = root.lstat()
    if not stat.S_ISDIR(identity.st_mode):
        raise ValueError("Invalid SFTP root")

    class PairedSession(asyncssh.SSHServerProcess):
        def shell_requested(self):
            return False

        def exec_requested(self, command):
            return False

        def subsystem_requested(self, subsystem):
            if subsystem == "zed-repl":
                return repl_approval is not None
            if subsystem == "zed-debug":
                return debug_approval is not None
            if subsystem == "zed-tasks":
                return task_approval is not None
            return subsystem in ("sftp", "zed-toolchains", "zed-git", "zed-navigation", "zed-trash")

    class Login(asyncssh.SSHServer):
        def session_requested(self):
            return PairedSession(paired_request, lambda chan: Files(chan, root, identity), 3, False)

        def public_key_auth_supported(self):
            return True

        def validate_public_key(self, username, key):
            return username == "duo" and key == allowed

    git_lock = asyncio.Lock()
    task_lock = asyncio.Lock()

    navigation_queue = paired_lsp.NavigationQueue()

    async def paired_request(process):
        if process.subsystem == "zed-toolchains":
            return await paired_toolchains.serve(process, root, identity)
        if process.subsystem == "zed-repl" and repl_approval is not None:
            return await paired_repl.serve(process, root, identity, task_lock, repl_approval)
        if process.subsystem == "zed-debug" and debug_approval is not None:
            return await paired_debug.serve(process, root, identity, task_lock, debug_approval)
        if process.subsystem == "zed-tasks" and task_approval is not None:
            return await paired_tasks.serve(process, root, identity, task_lock, task_approval)
        if process.subsystem == "zed-trash":
            return await serve_trash(process, root, identity, trash_root, git_lock)
        if process.subsystem == "zed-navigation":
            return await paired_lsp.serve(
                process, navigation_queue,
                lambda server, buffers, toolchain=None: navigation_sources(root, identity, server, buffers, toolchain))
        if process.subsystem != "zed-git" or process.command or git_lock.locked():
            process.exit(1)
            return
        try:
            async with asyncio.timeout(15), git_lock:
                size = int.from_bytes(await process.stdin.readexactly(4), "big")
                if not 0 < size <= 16384:
                    raise ValueError("taille")
                request = await process.stdin.readexactly(size)
                descriptor = os.open(root, DIRECTORY)
                try:
                    if project_id(os.fstat(descriptor)) != project_id(identity):
                        raise ValueError("dossier")
                    # Feed a typed request to one fixed executable, never a shell or Git CLI.
                    child = await asyncio.create_subprocess_exec(
                        BASE / "build/zed-git", "--paired-git",
                        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.DEVNULL, cwd=root,
                        env={"HOME": "/var/empty", "PATH": "/usr/bin:/bin",
                             "ZED_PROJECT": f"{identity.st_dev}:{identity.st_ino}",
                             **({"ZED_DUO_TEST_CERT": os.environ["ZED_DUO_TEST_CERT"]}
                                if root.parent.parent == BASE / "logs" and root.parent.name.startswith("qa-project-")
                                and "ZED_DUO_TEST_CERT" in os.environ else {})})
                    try:
                        output, _ = await child.communicate(request)
                    finally:
                        if child.returncode is None:
                            child.kill()
                            await child.wait()
                finally:
                    os.close(descriptor)
                if child.returncode or not 0 < len(output) <= 2 * 1024 * 1024:
                    raise ValueError("réponse")
        except (OSError, ValueError, asyncio.IncompleteReadError):
            output = json.dumps({"Err": "Git indisponible. Vérifiez le projet et relancez le serveur Mac mis à jour."}).encode()
        process.stdout.write(len(output).to_bytes(4, "big") + output)
        process.exit(0)

    return await asyncssh.create_server(
        Login, "127.0.0.1", 0, server_host_keys=[host],
        encoding=None,
        login_timeout=8, allow_pty=False, agent_forwarding=False, config=None)

@contextmanager
def project_root(base, name):
    source = base / "zed/crates/clock"
    if name == "qa":
        with TemporaryDirectory(prefix="qa-project-", dir=base / "logs") as directory:
            yield Path(shutil.copytree(source, Path(directory) / "clock", symlinks=True))
    else:
        root = base / "mac-project"
        if not root.exists():
            shutil.copytree(source, root, symlinks=True)
        if root.is_symlink():
            raise ValueError("No links")
        yield root


def device_id(path):
    # Match qa-device.sh and reject simctl selectors such as "booted".
    try:
        value = path.read_bytes().rstrip(b"\n").upper()
    except OSError as error:
        raise SystemExit("Identifiant de simulateur indisponible.") from error
    if not re.fullmatch(rb"[0-9A-F]{8}(?:-[0-9A-F]{4}){3}-[0-9A-F]{12}", value):
        raise SystemExit("Identifiant de simulateur invalide.")
    return value.decode("ascii")


def selected_device(base, arguments):
    if arguments not in ([], ["duo"], ["qa"]):
        raise SystemExit("Usage: ./mac-ssh.sh [duo|qa] [--tasks] [--debug] [--repl]")
    name = arguments[0] if arguments else "duo"
    primary = device_id(base / "duo.id")
    device = device_id(base / "qa.id") if name == "qa" else primary
    if name == "qa" and device == primary:
        raise SystemExit("Un Duo QA distinct du Duo principal est requis.")
    return name, device


async def main():
    os.umask(0o077)
    args = sys.argv[1:]
    tasks = "--tasks" in args
    debug = "--debug" in args
    repl = "--repl" in args
    if repl:
        args.remove("--repl")
    if tasks:
        args.remove("--tasks")
    if debug:
        args.remove("--debug")
    if (tasks or debug or repl) and not sys.stdin.isatty():
        raise SystemExit("Une session interactive sur le Mac est requise pour --tasks, --debug ou --repl.")
    name, device = selected_device(BASE, args)
    subprocess.run(["xcrun", "simctl", "bootstatus", device, "-b"], check=True)
    lock = (BASE / f"logs/{name}-sftp.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    with project_root(BASE, name) as root:
        await serve(device, root, tasks=tasks, debug=debug, repl=repl)


async def serve(device, root, *, tasks=False, debug=False, repl=False):
    data = app_data(device)
    allowed = asyncssh.read_public_key(data / "id_ed25519.pub")
    host = asyncssh.generate_private_key("ssh-ed25519")
    stop = asyncio.Event()
    for sig in (signal.SIGTERM, signal.SIGINT):
        asyncio.get_running_loop().add_signal_handler(sig, stop.set)
    identity = root.lstat()
    trash = Path.home() / "Library/Application Support/Zed Duo/Trash"
    async with await start(root, allowed, host, identity, trash,
                           task_approval=paired_tasks.confirm if tasks else None,
                           repl_approval=paired_tasks.confirm if repl else None,
                           debug_approval=paired_tasks.confirm if debug else None) as server:
        config = dict(project_id=project_id(identity), preserves_metadata=True, tasks=tasks, debug=debug, repl=repl,
                      server=dict(host="127.0.0.1",port=server.get_port(),
                                  user="duo",label="Ce Mac",root="/"),
                      pin=host.get_fingerprint("sha256"), expires=int(time.time())+TTL)
        try:
            save(data / "mac.json", config)
            print("SFTP 127.0.0.1", server.get_port(),"until", time.strftime("%H:%M",time.localtime(config["expires"])), flush=True)
            try:
                await asyncio.wait_for(stop.wait(), TTL)
            except TimeoutError:
                pass
        finally:
            profile=app_data(device) / "mac.json"
            if profile.exists() and json.loads(profile.read_text()) == config:
                profile.unlink()
            print("SFTP stopped",flush=True)

if __name__ == "__main__":
    asyncio.run(main())
