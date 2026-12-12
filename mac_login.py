"""Loopback SFTP for one simulator and a disposable copy of a Zed crate."""
import asyncio
import fcntl
import json
import os
from pathlib import Path
import shutil
import signal
import sys
import time
import asyncssh
from import_hosts import app_data, save

BASE = Path(__file__).resolve().parent
TTL = 3600

class Files(asyncssh.SFTPServer):
    def __init__(self, channel, root):
        if root.is_symlink() or not root.is_dir():
            raise ValueError("Invalid SFTP root")
        self.root = root.resolve()
        super().__init__(channel, chroot=os.fsencode(self.root))

    def map_path(self, path):
        mapped = super().map_path(path)
        location = Path(os.fsdecode(mapped))
        if not location.resolve().is_relative_to(self.root):
            raise asyncssh.SFTPPermissionDenied("Outside project")
        for p in (location, *location.parents):
            if p == self.root:
                break
            if p.is_symlink() or (p.exists() and not p.is_dir() and
                                  (not p.is_file() or p.stat().st_nlink != 1)):
                raise asyncssh.SFTPPermissionDenied("No links or special files")
        return mapped

    def symlink(self, *args):
        raise asyncssh.SFTPPermissionDenied("No links")
    link = symlink

async def start(root, allowed, host):
    class Login(asyncssh.SSHServer):
        def public_key_auth_supported(self):
            return True

        def validate_public_key(self, username, key):
            return username == "duo" and key == allowed

    return await asyncssh.create_server(
        Login, "127.0.0.1", 0, server_host_keys=[host],
        sftp_factory=lambda chan: Files(chan, root), encoding=None,
        login_timeout=8, allow_pty=False, agent_forwarding=False, config=None)

async def main():
    os.umask(0o077)
    name = "qa" if sys.argv[1:] == ["qa"] else "duo"
    lock = (BASE / f"logs/{name}-sftp.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    root = BASE / ("mac-project" if name=="duo" else "logs/qa-project")
    if not root.exists():
        shutil.copytree(BASE / "zed/crates/clock", root, symlinks=True)
    if root.is_symlink():
        raise ValueError("No links")
    device = (BASE / f"{name}.id").read_text().strip()
    data = app_data(device)
    allowed = asyncssh.read_public_key(data / "id_ed25519.pub")
    host = asyncssh.generate_private_key("ssh-ed25519")
    stop = asyncio.Event()
    for sig in (signal.SIGTERM, signal.SIGINT):
        asyncio.get_running_loop().add_signal_handler(sig, stop.set)
    async with await start(root, allowed, host) as server:
        config = dict(server=dict(host="127.0.0.1",port=server.get_port(),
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
