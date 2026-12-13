"""Verify project-panel changes on disk, in local storage and over loopback SFTP."""
import asyncio
import fcntl
import json
import os
from pathlib import Path
from unittest.mock import patch
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

import asyncssh
import mac_login as mac
from test_remote_resume import sim, wait


async def conflict(data, run, sibling):
    target = sibling / "archive/ok.txt"
    original = sibling / "ok.txt"
    for action in ("gone", "retry"):
        await wait(data / f"qa-tree-{action}-{run}.ok")
        if action == "gone":
            assert not target.exists()
            original.write_text("changed after copy")
            target.write_text("homonym")
        else:
            assert target.read_text() == "homonym"
            target.unlink()
            assert original.read_text() == "changed after copy"
        (data / f"qa-tree-{action}-ready-{run}.ok").write_text("ok")


async def test(device, mode, screenshot, move_screen, copy_screen, trash_screen, duplicate_screen, scope_screen, find_screen):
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
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as trash:
            root = local if mode == "local" else Path(folder)
            sample = root / "identifiants.txt"
            original = "id1 id20 ID3 xid4\nid5 🦀 id1"
            sample.write_text(original)
            scope = root / "zone [a], !b"
            (scope / "nested").mkdir(parents=True)
            neighbor = root / "zone [a], !b2"
            neighbor.mkdir()
            scoped = [scope / "source.txt", scope / "nested/unicode.txt", neighbor / "source.txt", root / "outside.txt"]
            for path in scoped:
                path.write_text("duo-needle")
            src = root / "src.v1"
            src.mkdir()
            (src / "東京.test.rs").write_text("42\n")
            (src / "closed.py").write_text("x = 0\n")
            (src / "extras.txt").write_text("original\n")
            (src / "empty").mkdir()
            (src / "assets").mkdir()
            binary = bytes(range(256)) * 331
            (src / "assets/icon.bin").write_bytes(binary)
            script = src / "assets/build.sh"
            script.write_bytes(b"#!/bin/sh\nexit 0\n")
            script.chmod(0o700)
            sibling = root / "src.v1-other"
            sibling.mkdir()
            (sibling / "archive").mkdir()
            (sibling / "archive/selection.txt").write_text("foo + foo + foo")
            (sibling / "pending.txt").write_text("cut before duplication")
            (sibling / "unsupported").mkdir()
            (sibling / "unsupported" / f".zed-{uuid.uuid4()}").write_text("reserved")
            (sibling / "name.py").write_text("taken\n")
            (sibling / "name copy.py").write_text("taken too\n")
            (sibling / "ok.txt").write_text("unrelated\n")
            host = asyncssh.generate_private_key("ssh-ed25519")
            failures = []
            write = mac.Files.write
            if mode != "local":
                interrupted = sibling / "interrupted"
                interrupted.mkdir()
                (interrupted / "first").write_text("intact")
                (interrupted / "second").write_bytes(b"a" * 32768 + b"fail-copy-write")

            def reject_chunk(files, obj, offset, data):
                if offset == 32768 and data == b"fail-copy-write":
                    failures.append(offset)
                    raise asyncssh.SFTPFailure("Injected copy failure")
                return write(files, obj, offset, data)

            with patch.object(mac.Files, "write", reject_chunk):
                async with await mac.start(root, asyncssh.read_public_key(pub), host, root.lstat(), Path(trash) / "trash") as server:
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
                    checker = asyncio.create_task(conflict(data,run,sibling)) if mode != "sftp" else None
                    try:
                        if mode == "local":
                            for key, image, delay in (("screen", screenshot, .95),
                                                      ("paste", move_screen, .35),
                                                      ("copy", copy_screen, .4),
                                                      ("trash", trash_screen, .4),
                                                      ("duplicate", duplicate_screen, .4),
                                                      ("scope", scope_screen, .4),
                                                      ("find", find_screen, .4)):
                                if not image:
                                    continue
                                screen = data / f"qa-tree-{key}-{run}.ok"
                                for _ in range(400):
                                    if screen.exists() or marker.exists():
                                        break
                                    await asyncio.sleep(.05)
                                if screen.exists():
                                    await asyncio.sleep(delay)
                                    sim("io", device, "screenshot", "--display=1", image)
                        result = await wait(marker)
                        if result != "ok":
                            raise RuntimeError(mode + " " + result)
                        if checker:
                            await checker
                            # The workspace debounces writes. Wait for the close to reach disk.
                            async with asyncio.timeout(5):
                                while True:
                                    record = json.loads(settings.read_text())
                                    paths = record["open_tabs"] if mode == "local" else record["ssh_sessions"][0]["paths"]
                                    if len(paths) == 5 and "src.v1-other/[été] test.md" not in paths:
                                        break
                                    await asyncio.sleep(.05)
                    finally:
                        if checker:
                            checker.cancel()
                            await asyncio.gather(checker,return_exceptions=True)
                        # Preserve the first failure if the app has already exited.
                        if sys.exc_info()[0] is not None:
                            try:
                                sim("terminate", device, app)
                            except subprocess.CalledProcessError:
                                pass
                        else:
                            sim("terminate", device, app)
            assert not (root / "src.next").exists()
            if mode != "local":
                assert failures == [32768, 32768], failures
                assert not (sibling / "interrupted copy").exists()
                assert (interrupted / "first").read_text() == "intact"
                assert (interrupted / "second").stat().st_size == 32768 + len(b"fail-copy-write")
                print("ZED_TREE_ROLLBACK_OK", mode, "partial write · no temporary file · no publication", flush=True)
            new = sibling / "src.next"
            assert not src.exists() and not (new / "東京.test.rs").exists()
            assert not (new / "name.py").exists()
            assert (sibling / "name.py").read_text() == "taken\n"
            assert (sibling / "name copy.py").read_text() == "taken too\n"
            for n in (1, 2, 3, 4):
                clone = sibling / f"name copy {n}.py"
                assert clone.read_text() == "taken\n" and not clone.samefile(sibling / "name.py")
            assert (sibling / "archive/ok.txt").read_text() == "unrelated\n"
            assert not (sibling / "unsupported copy").exists()
            copy = sibling / "src.next copy"
            assert (copy / "assets/icon.bin").read_bytes() == binary
            assert (copy / "assets/build.sh").stat().st_mode & 0o100
            assert (copy / "empty").is_dir() and not list((copy / "empty").iterdir())
            assert (copy / "extras.txt").read_text() == "original\n"
            duplicate = sibling / "src.next copy 1"
            assert (duplicate / "assets/icon.bin").read_bytes() == binary
            assert not (duplicate / "assets/icon.bin").samefile(new / "assets/icon.bin")
            assert (duplicate / "assets/build.sh").stat().st_mode & 0o100
            assert (duplicate / "empty").is_dir()
            assert sorted(p.name for p in (new / "assets").iterdir()) == ["build.sh", "icon.bin"]
            assert not (sibling / "pending.txt").exists()
            assert (sibling / "archive/pending.txt").read_text() == "cut before duplication"
            assert (sibling / "archive/selection.txt").read_text() == "foo + foo + foo"
            assert all(p.read_text() == "duo-needle" for p in scoped)
            assert sample.read_text() == original
            print("ZED_BUFFER_FIND_OK",mode,"touch · shortcuts · scope · regex · case · word · history · captures · lookbehind · next · all · undo · multicursor · word under cursor · unchanged",flush=True)
            print("ZED_TREE_SEARCH_OK",mode,"touch · keyboard · folder · parent · root · literal path · preview · clear · unchanged",flush=True)
            print("ZED_TREE_DUPLICATE_OK", mode, "touch · Cmd-D · selection · paths · clipboards · interrupted · repeat · nested · no implicit selection", flush=True)
            (copy / "assets/icon.bin").write_bytes(b"modified")
            assert (new / "assets/icon.bin").read_bytes() == binary
            assert len(list(root.rglob(".zed-*"))) == 1
            assert (sibling / "archive/total.py").read_text() == "44\n"
            assert (new / "extras.txt").read_text() == "original\n"
            assert (new / "closed.py").read_text() == "x = 0\n"
            assert (sibling / "ok.txt").read_text() == ("unrelated\n" if mode == "sftp" else "changed after copy")
            record = json.loads(settings.read_text())
            assert record["disable_open_on_paste"]
            paths = record["open_tabs"] if mode == "local" else record["ssh_sessions"][0]["paths"]
            assert set(paths) == {"src.v1-other/archive/total.py", "src.v1-other/src.next/extras.txt", "src.v1-other/src.next/closed.py",
                                  "src.v1-other/ok.txt", "src.v1-other/name copy 1.py"}, paths
            if mode != "sftp":
                assert (sibling / "[été] test.md").read_text() == "brouillon"
                assert (sibling / "new-folder").is_dir()
                assert not list(Path(trash).rglob("item"))
                print("ZED_TREE_TRASH_OK",mode,"touch · cancel · dirty · undo copy · conflict · redo · restore folder · new file · new directory",flush=True)
            else:
                print("ZED_TREE_TRASH_OK",mode,"unsupported · original preserved",flush=True)
            print("ZED_TREE_COPY_OK", mode, "touch · Cmd-C · repeat · after cut · folder · executable · binary · empty · collision · unsupported · auto-open", flush=True)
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
                             sys.argv[3] if len(sys.argv) > 3 else None,
                             sys.argv[4] if len(sys.argv) > 4 else None,
                             sys.argv[5] if len(sys.argv) > 5 else None,
                             sys.argv[6] if len(sys.argv) > 6 else None,
                             sys.argv[7] if len(sys.argv) > 7 else None,
                             sys.argv[8] if len(sys.argv) > 8 else None))
