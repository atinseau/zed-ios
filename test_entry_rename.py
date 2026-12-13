"""Verify project-panel changes on disk, in local storage and over loopback SFTP."""
import asyncio
import fcntl
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time
import uuid

import asyncssh
import mac_login as mac
from test_remote_resume import sim, wait


async def test(device, mode, screenshot, move_screen):
    app = "org.local.zed.ios"
    data = mac.app_data(device)
    pub = data / "id_ed25519.pub"
    profile = data / "mac.json"
    if profile.exists():
        raise RuntimeError("Profil Ce Mac déjà présent sur le Duo QA")
    if not pub.exists():
        sim("launch", "--terminate-running-process", device, app)
        await wait(pub)
    run = str(uuid.uuid4())
    settings = data / f"qa-settings-{run}.json"
    marker = data / f"qa-tree-{mode}-{run}.ok"
    local = data.parents[2] / "Documents" / f"QA-{run}"
    local.mkdir()
    config = None
    try:
        (local / "duo.txt").write_text("local\n")
        initial = dict(recent=[local.name, "duo.txt"], open_tabs=["duo.txt"])
        with tempfile.TemporaryDirectory() as folder:
            root = local if mode == "local" else Path(folder)
            src = root / "src.v1"
            src.mkdir()
            (src / "東京.test.rs").write_text("42\n")
            (src / "closed.py").write_text("x = 0\n")
            (src / "extras.txt").write_text("original\n")
            sibling = root / "src.v1-other"
            sibling.mkdir()
            (sibling / "archive").mkdir()
            (sibling / "name.py").write_text("taken\n")
            (sibling / "name copy.py").write_text("taken too\n")
            (sibling / "ok.txt").write_text("unrelated\n")
            host = asyncssh.generate_private_key("ssh-ed25519")
            async with await mac.start(root, asyncssh.read_public_key(pub), host, root.lstat()) as server:
                port = server.get_port()
                pin = host.get_fingerprint("sha256")
                remote = dict(host="127.0.0.1", port=port, user="duo", label="Ce Mac", root="/")
                if mode == "mac":
                    config = dict(project_id=mac.project_id(root.lstat()), preserves_metadata=True,
                                  server=remote, pin=pin, expires=int(time.time()) + 600)
                    mac.save(profile, config)
                elif mode == "sftp":
                    initial.update(servers=[dict(remote, label="Tree")], pins={f"[127.0.0.1]:{port}": pin})
                mac.save(settings, initial)
                env = dict(os.environ, SIMCTL_CHILD_ZED_IOS_RECOVERY_ID=run,
                           SIMCTL_CHILD_ZED_IOS_RECOVERY_STAGE="tree-" + mode)
                sim("launch", "--terminate-running-process", device, app, env=env)
                try:
                    if screenshot and mode == "local":
                        screen = data / f"qa-tree-screen-{run}.ok"
                        for _ in range(300):
                            if screen.exists() or marker.exists():
                                break
                            await asyncio.sleep(.05)
                        if screen.exists():
                            await asyncio.sleep(.95)
                            sim("io", device, "screenshot", "--display=1", screenshot)
                    if move_screen and mode == "local":
                        screen = data / f"qa-tree-paste-{run}.ok"
                        for _ in range(400):
                            if screen.exists() or marker.exists():
                                break
                            await asyncio.sleep(.05)
                        if screen.exists():
                            await asyncio.sleep(.35)
                            sim("io", device, "screenshot", "--display=1", move_screen)
                    result = await wait(marker)
                    if result != "ok":
                        raise RuntimeError(mode + " " + result)
                finally:
                    sim("terminate", device, app)
            assert not (root / "src.next").exists()
            new = sibling / "src.next"
            assert not src.exists() and not (new / "東京.test.rs").exists()
            assert not (new / "name.py").exists()
            assert (sibling / "name.py").read_text() == "taken\n"
            assert (sibling / "name copy.py").read_text() == "taken too\n"
            assert not (sibling / "name copy 1.py").exists()
            assert (sibling / "archive/total.py").read_text() == "44\n"
            assert (new / "extras.txt").read_text() == "original\n"
            assert (new / "closed.py").read_text() == "x = 0\n"
            assert (sibling / "ok.txt").read_text() == "unrelated\n"
            record = json.loads(settings.read_text())
            paths = record["open_tabs"] if mode == "local" else record["ssh_sessions"][0]["paths"]
            assert set(paths) == {"src.v1-other/archive/total.py", "src.v1-other/src.next/extras.txt", "src.v1-other/src.next/closed.py",
                                  "src.v1-other/ok.txt"}, paths
            print("ZED_TREE_MOVE_OK", mode, "touch · cut · escape · arrows · parent · next/prev directory · paste · collision · cycle · undo/redo · reparent · save · nested path", flush=True)
            print("ZED_TREE_RENAME_OK", mode, "touch · cancel · create dialogs · ⇧F10 · Unicode · F2 · folder · undo/redo · draft · pin · split · save · reopen", flush=True)
    finally:
        if config and profile.exists() and json.loads(profile.read_text()) == config:
            profile.unlink()
        for path in data.glob(f"qa-tree-*-{run}.ok"):
            path.unlink()
        settings.unlink(missing_ok=True)
        shutil.rmtree(local)
        shutil.rmtree(data / f"qa-recovery-{run}", ignore_errors=True)


if __name__ == "__main__":
    os.umask(0o077)
    name, device = mac.selected_device(mac.BASE, ["qa"])
    if name != "qa" or device != sys.argv[1]:
        raise RuntimeError("Duo QA distinct requis")
    with (mac.BASE / "logs/qa-sftp.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for mode in ("local", "mac", "sftp"):
            asyncio.run(test(device, mode, sys.argv[2] if len(sys.argv) > 2 else None,
                             sys.argv[3] if len(sys.argv) > 3 else None))
