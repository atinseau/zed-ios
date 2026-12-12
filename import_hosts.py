"""Export only literal connection metadata to one simulator. Never execute SSH config."""
from pathlib import Path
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

def profiles(home):
    aliases = {}
    groups = []
    config = home / ".ssh/config"
    if config.is_file():
        for line in config.read_text().splitlines():
            try:
                words = shlex.split(re.sub(r"^(\s*\w+)\s*=\s*", r"\1 ", line), comments=True)
            except ValueError:
                continue
            if len(words) < 2:
                continue
            key, value = words[0].lower(), words[1]
            if key == "match":
                groups = []
            elif key == "host":
                groups = [aliases.setdefault(n, {}) for n in words[1:] if re.fullmatch(r"[a-zA-Z0-9._:-]+", n)]
            elif key in ("hostname", "user", "port"):
                for group in groups:
                    group.setdefault(key, value)
    result = []
    def add(alias, user=None, port=None, root=".", label=None):
        opts = aliases.get(alias, {})
        host = opts.get("hostname", alias)
        user = user or opts.get("user", getpass.getuser())
        try:
            port = int(port or opts.get("port", 22))
        except (ValueError,TypeError):
            return
        if not (0 < port <= 65535 and re.fullmatch(r"[a-zA-Z0-9._:-]+", host) and re.fullmatch(r"[a-zA-Z0-9._-]+",user)):
            return
        entry = dict(label=label or alias,user=user,host=host,port=port,root=root)
        if entry not in result:
            result.append(entry)
    for name in aliases:
        add(name)
    zed = home / ".config/zed/settings.json"
    if zed.is_file():
        import json5
        for connection in json5.loads(zed.read_text()).get("ssh_connections",[]) or []:
            if not isinstance(connection,dict) or not isinstance(connection.get("host"),str):
                continue
            folders = [p for pr in connection.get("projects",[]) if isinstance(pr,dict) for p in pr.get("paths",[]) if isinstance(p,str)]
            for folder in folders or ["."]:
                add(connection["host"],connection.get("username"),connection.get("port"),folder,connection.get("nickname"))
    return result

if __name__=="__main__":
    entries = profiles(Path.home())
    save(app_data(sys.argv[1]) / "imported.json",entries)
    print(f"{len(entries)} profil(s) importé(s)")
