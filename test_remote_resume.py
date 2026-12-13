"""Restart the Duo QA app against temporary loopback SSH projects only."""
import asyncio
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from unittest.mock import patch

import asyncssh
import mac_login as mac


def sim(*args, **kwargs):
    subprocess.run(["xcrun", "simctl", *args], check=True, stdout=subprocess.DEVNULL, **kwargs)


async def wait(path):
    async with asyncio.timeout(35):
        while not path.is_file():
            await asyncio.sleep(.05)
    return path.read_text()


async def test(device, root, screenshot=None, recent_screenshot=None):
    app = "org.local.zed.ios"
    data = mac.app_data(device)
    pub = data / "id_ed25519.pub"
    profile = data / "mac.json"
    if profile.exists():
        raise RuntimeError("Profil Ce Mac déjà présent sur le Duo QA")
    if not pub.exists():
        sim("launch", "--terminate-running-process", device, app)
        await wait(pub)
    allowed = asyncssh.read_public_key(pub)
    run = str(uuid.uuid4())
    settings = data / f"qa-settings-{run}.json"
    local = data.parents[2] / "Documents" / f"QA-{run}"
    local.mkdir()
    (local / "duo.txt").write_text("local\n")
    recent = [local.name, "duo.txt"]
    initial = dict(recent=recent, open_tabs=["duo.txt"])
    src = root / "src"
    src.mkdir()
    total = src / "total.rs"
    price = src / "price.rs"
    lost = src / "lost.rs"
    clock = local.parent / f'clock-{run[:6]}'
    previous = local.parent / f'QA-original-{run}'
    clock.mkdir()
    screen = data / f"qa-screen-{run}.ok"
    config = None

    def snapshot():
        assert settings.stat().st_mode & 0o077 == 0
        record = json.loads(settings.read_text())
        assert record["recent"] == recent and record["open_tabs"] == ["duo.txt"]
        return record

    def seed():
        price.write_text("fn price() {}\n")
        total.write_text("fn total() {}\n")
        lost.write_text("fn lost() {}\n")

    def change():
        total.write_text("fn total() { changed(); }\n")
        lost.unlink()

    async def stage(name):
        marker = data / f"qa-ssh-{name}-{run}.ok"
        env = dict(os.environ, SIMCTL_CHILD_ZED_IOS_RECOVERY_ID=run,
                   SIMCTL_CHILD_ZED_IOS_RECOVERY_STAGE="ssh-" + name)
        sim("launch", "--terminate-running-process", device, app, env=env)
        try:
            capture = {"paired": (screen, screenshot),
                       "recent-round": (data / f"qa-recents-{run}.ok", recent_screenshot)}.get(name)
            if capture and capture[1]:
                ready, destination = capture
                for _ in range(300):
                    if ready.exists() or marker.exists():
                        break
                    await asyncio.sleep(.05)
                if ready.exists():
                    await asyncio.sleep(.55)
                    sim("io", device, "screenshot", "--display=1", destination)
            result = await wait(marker)
            if result != "ok":
                raise RuntimeError(name + " " + result)
            snapshot()
            if name in ("close", "manual-forget"):
                # The UI marker precedes the debounced session write. Keep the process
                # alive until the new state is durable, then check it again after exit.
                async with asyncio.timeout(5):
                    while snapshot().get("ssh_sessions"):
                        await asyncio.sleep(.05)
            print("ZED_SSH_RESTART_STAGE_OK", name, flush=True)
        finally:
            sim("terminate", device, app)

    def paired(server, host, project):
        nonlocal config
        config = dict(project_id=mac.project_id(project.lstat()), preserves_metadata=True,
                      server=dict(host="127.0.0.1", port=server.get_port(),
                                  user="duo", label="Ce Mac", root="/"),
                      pin=host.get_fingerprint("sha256"), expires=int(time.time()) + 600)
        mac.save(profile, config)

    def checkpoint():
        row, = snapshot()["ssh_sessions"]
        assert row["paths"] == ["src/price.rs", "src/lost.rs", "src/total.rs"], row
        layout = row["layout"]
        assert layout["active"] == "src/total.rs" and layout["pair"]["other"] == "src/price.rs"
        assert layout["tabs"]["src/price.rs"]["pinned"]
        assert layout["tabs"]["src/total.rs"]["position"]["ranges"] == [[[0, 3], [0, 8]]]
        assert "fn price" not in str(row) and "SHA256:" not in str(row)

    try:
        seed()
        mac.save(settings, initial)
        first = asyncssh.generate_private_key("ssh-ed25519")
        second = asyncssh.generate_private_key("ssh-ed25519")
        async with await mac.start(root, allowed, first, root.lstat()) as server:
            paired(server, first, root)
            await stage("seed")
            checkpoint()
            saved = snapshot()
            # Reserve the second port before shutting down the first listener.
            renewed = await mac.start(root, allowed, second, root.lstat())
            assert renewed.get_port() != server.get_port()
        async with renewed:
            change()
            paired(renewed, second, src)
            await stage("other")
            paired(renewed, second, root)
            invalid = snapshot()
            invalid["ssh_sessions"][0]["paths"].append("../escape.rs")
            mac.save(settings, invalid)
            await stage("corrupt")
            mac.save(settings, saved)
            requests = []

            def moved_root(self, path):
                requests.append(path)
                return b"/other"

            # A changed root must be rejected before requesting even the
            # canonical name of a saved file, not just before reading it.
            with patch.object(mac.Files, "realpath", moved_root):
                await stage("root")
            assert requests == [b"/", b"/other"], requests
            await stage("paired")
            await stage("race")
            mac.save(settings, saved)
            await stage("close")
            assert not snapshot().get("ssh_sessions")
            mac.save(settings, saved)
            price.unlink()
            total.unlink()
            await stage("empty")
            assert json.loads(profile.read_text()) == config
            profile.unlink()
            seed()
            port = renewed.get_port()
            manual = dict(initial, servers=[dict(config["server"], label=clock.name)],
                          pins={f"[127.0.0.1]:{port}": config["pin"]})
            mac.save(settings, manual)
            await stage("manual-seed")
            checkpoint()
            change()
            await stage("manual-resume")

            (clock / "src").mkdir()
            (clock / "lib.rs").write_text("mod total;\n")
            file = clock / "src/total.rs"
            file.write_text("fn total() {}\n")
            await stage("recent-seed")
            record = snapshot()
            local_row, = [r for r in record["recent_projects"] if r["key"] == {"Local": clock.name}]
            assert local_row["local"]["layout"]["pair"]["columns"]
            assert "mod total" not in str(record)
            file.write_text("fn total() { local_changed(); }\n")
            await stage("recent-round")
            await stage("recent-race")
            clock.rename(previous)
            clock.mkdir()
            (clock / "src").mkdir()
            file.write_text("fn total() { wrong_directory(); }\n")
            await stage("recent-replaced")
            assert "wrong_directory" in file.read_text()
        await stage("recent-offline")
        record = snapshot()
        record["recent_projects"].extend({"key": {"Local": f"history-{i}"}} for i in range(24))
        mac.save(settings, record)
        await stage("recent-remove")
        removed = snapshot()["recent_projects"]
        assert len(removed) == 23 and sum("Ssh" in r["key"] for r in removed) == 1
        assert all(r["key"] != {"Local": clock.name} for r in removed)
        assert file.is_file() and (previous / "lib.rs").is_file()
        print("ZED_IOS_RECENTS_OK 6 launches · touch · keyboard · homonyms · local/SSH layouts · race · replaced · offline · top/middle/end")
        async with await asyncssh.create_server(asyncssh.SSHServer, "127.0.0.1", port,
                                               server_host_keys=[first], config=None):
            await stage("manual-key")
            await stage("manual-forget")
            assert not snapshot().get("ssh_sessions") and not snapshot()["servers"]
        assert all("Ssh" not in r["key"] for r in snapshot()["recent_projects"])
        assert (local / "duo.txt").read_text() == "local\n"
        print("ZED_IOS_SSH_RESTART_OK 18 launches · paired renewal · manual key refusal · root · race · missing · close · forget")
    finally:
        if config and profile.exists() and json.loads(profile.read_text()) == config:
            profile.unlink()
        for path in data.glob(f"qa-*-{run}.ok"):
            path.unlink()
        settings.unlink(missing_ok=True)
        (local / "duo.txt").unlink()
        local.rmdir()
        for fixture in (clock, previous):
            if fixture.exists():
                shutil.rmtree(fixture)
        shutil.rmtree(data / f"qa-recovery-{run}", ignore_errors=True)


if __name__ == "__main__":
    os.umask(0o077)
    name, device = mac.selected_device(mac.BASE, ["qa"])
    if name != "qa" or device != sys.argv[1]:
        raise RuntimeError("Duo QA distinct requis")
    with (mac.BASE / "logs/qa-sftp.lock").open("a") as lock, tempfile.TemporaryDirectory() as folder:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        asyncio.run(test(device, Path(folder), *sys.argv[2:]))
