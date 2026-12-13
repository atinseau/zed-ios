"""Export only literal connection metadata to one simulator. Never execute SSH config."""
from pathlib import Path
import json5
import getpass
import json
import shlex
import subprocess
import sys
import re
import tempfile
import os

def app_data(device):
    path = subprocess.check_output(["xcrun", "simctl", "get_app_container", device, "org.local.zed.ios", "data"], text=True)
    data = Path(path.strip()) / "Library/Application Support/Zed"
    data.mkdir(mode=0o700, parents=True, exist_ok=True)
    return data

def save(path, values):
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as out:
        json.dump(values, out, ensure_ascii=False)
    os.replace(out.name, path)

def read_optional(path):
    try:
        return path.read_text()
    except FileNotFoundError:
        return ""


def ssh_aliases(text, errors):
    aliases = {}
    defaults = {}
    groups = [defaults]
    for line in text.splitlines():
        try:
            words = shlex.split(re.sub(r"^(\s*\w+)\s*=\s*", r"\1 ", line), comments=True)
        except ValueError:
            errors.append("SSH")
            groups = []
            continue
        if len(words) < 2:
            if words and words[0].lower() in ("host", "match"):
                errors.append("SSH")
                groups = []
            continue
        key, value = words[0].lower(), words[1]
        if key == "match":
            groups = []
        elif key == "host":
            groups = [aliases.setdefault(name, defaults.copy()) for name in words[1:]
                      if re.fullmatch(r"[a-zA-Z0-9._:-]+", name)]
        elif key in ("hostname", "user", "port"):
            for group in groups:
                group.setdefault(key, value)
    return aliases, defaults


def connections(text):
    settings = json5.loads(text) if text.strip() else {}
    if not isinstance(settings, dict):
        raise ValueError("Invalid settings")
    entries = settings.get("ssh_connections")
    if entries is None:
        return []
    if not isinstance(entries, list):
        raise ValueError("Invalid connections")
    return entries


def unicode_text(value):
    # json5 can leave escaped non-BMP characters as two surrogate code units.
    # Strict decoding combines valid pairs and rejects isolated halves.
    return value.encode("utf-16-le", "surrogatepass").decode("utf-16-le")


def profiles(home, errors=None):
    if errors is None:
        errors = []
    try:
        aliases, defaults = ssh_aliases(read_optional(home / ".ssh/config"), errors)
    except (OSError, ValueError):
        errors.append("SSH")
        return []
    # Even an explicit Zed user and port can still depend on HostName.
    if "SSH" in errors:
        return []
    try:
        entries = connections(read_optional(home / ".config/zed/settings.json"))
    except (OSError, ValueError, RecursionError):
        entries = []
        errors.append("Zed")

    result = []
    def add(alias, user=None, port=None, root=".", label=None):
        options = aliases.get(alias, defaults)
        host = options.get("hostname", alias)
        if user is None:
            user = options.get("user") or getpass.getuser()
        if port is None:
            port = options.get("port", 22)
        if isinstance(port, str) and port.isdecimal():
            port = int(port)
        if not (type(port) is int and 0 < port <= 65535
                and re.fullmatch(r"[a-zA-Z0-9._:-]+", host)
                and isinstance(user, str) and re.fullmatch(r"[a-zA-Z0-9._-]+", user)
                and (label is None or isinstance(label, str))):
            raise ValueError("Invalid profile")
        entry = dict(label=unicode_text(label or alias), user=user, host=host, port=port,
                     root=unicode_text(root))
        if entry not in result:
            result.append(entry)

    for name in aliases:
        try:
            add(name)
        except ValueError:
            errors.append("profil")
    for connection in entries:
        try:
            if not isinstance(connection, dict) or not isinstance(connection.get("host"), str):
                raise ValueError("Invalid host")
            # Desktop forwards these options to SSH. Ignoring them can change
            # the host, user or port, and we only import literal profiles.
            if connection.get("args") not in (None, []):
                errors.append("args")
                continue
            projects = connection.get("projects")
            if projects is not None and not isinstance(projects, list):
                raise ValueError("Invalid projects")
            folders = []
            for project in projects or []:
                paths = project.get("paths") if isinstance(project, dict) else None
                if not isinstance(paths, list):
                    errors.append("profil")
                    continue
                for path in paths:
                    if isinstance(path, str) and path and "\0" not in path:
                        folders.append(path)
                    else:
                        errors.append("profil")
            if projects and not folders:
                continue
            for folder in folders or ["."]:
                try:
                    add(connection["host"], connection.get("username"), connection.get("port"),
                        folder, connection.get("nickname"))
                except ValueError:
                    errors.append("profil")
        except ValueError:
            errors.append("profil")
    return result


def refresh(home, destination):
    errors = []
    entries = profiles(home, errors)
    if errors:
        print("Import SSH incomplet. Vérifiez les profils SSH et Zed.", file=sys.stderr)
        # Only a source failure makes the previous cache safer to keep.
        # A complete read can legitimately retire every cached destination.
        if ("Zed" in errors or "SSH" in errors) and (not entries or destination.exists()):
            return
    save(destination, entries)
    print(f"{len(entries)} profil(s) importé(s)")


if __name__ == "__main__":
    try:
        refresh(Path.home(), app_data(sys.argv[1]) / "imported.json")
    except (OSError, subprocess.SubprocessError, ValueError):
        sys.exit("Import SSH indisponible.")
