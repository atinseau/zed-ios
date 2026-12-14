"""Exercise the GPUI preview in disposable local, paired and manual workspaces."""

import asyncio
import fcntl
import json
import os
import shutil
import sys
import tempfile
import time
import uuid
from contextlib import asynccontextmanager, closing
from pathlib import Path

import asyncssh

import mac_login as mac
from test_remote_resume import sim, wait


async def run_preview(
    device, mode, images, kind, names, fixture, capture_mode, carry=None
):
    app = "org.local.zed.ios"
    data = mac.app_data(device)
    pub = data / "id_ed25519.pub"
    profile = data / "mac.json"
    if profile.exists():
        raise RuntimeError("Profil existant sur le Duo QA")
    if not pub.exists():
        await asyncio.to_thread(
            sim, "launch", "--terminate-running-process", device, app
        )
        await wait(pub)
    run = str(uuid.uuid4())
    settings = data / f"qa-settings-{run}.json"
    stage = f"tree-{kind}-{mode}"
    marker = data / f"qa-{stage}-{run}.ok"
    local = data.parents[2] / "Documents" / f"QA-{run}"
    local.mkdir()
    config = None
    proc = None
    # Close the client before the SSH listener. Otherwise a failed assertion
    # with a live kernel can leave the listener waiting for the client forever.
    @asynccontextmanager
    async def session():
        try:
            yield
        finally:
            if proc and proc.returncode is None:
                stop = await asyncio.create_subprocess_exec(
                    "xcrun", "simctl", "terminate", device, app
                )
                await asyncio.wait_for(stop.wait(), timeout=10)
                await asyncio.wait_for(proc.wait(), timeout=10)

    try:
        (local / "duo.txt").write_text("local\n")
        initial = {"recent": [local.name, "duo.txt"], "open_tabs": ["duo.txt"]}
        if kind in ("sw", "eo"):
            initial = {"recent": [local.name, "main.py"], "open_tabs": ["main.py"]}
        with tempfile.TemporaryDirectory() as folder:
            root = local if mode == "local" else Path(folder)
            verify = fixture(root, local) if kind == "dl" else fixture(root)
            host = asyncssh.generate_private_key("ssh-ed25519")
            async with await mac.start(
                root, asyncssh.read_public_key(pub), host, root.lstat(),
                repl_approval=getattr(verify, "repl_approval", None) if mode == "mac" else None,
                debug_approval=getattr(verify, "debug_approval", None) if mode == "mac" else None,
                task_approval=getattr(verify, "task_approval", None) if mode == "mac" else None,
            ) as server, session():
                remote = {
                    "host": "127.0.0.1",
                    "port": server.get_port(),
                    "user": "duo",
                    "label": "Ce Mac",
                    "root": "/",
                }
                pin = host.get_fingerprint("sha256")
                if mode == "mac":
                    config = {
                        "project_id": mac.project_id(root.lstat()),
                        "repl": hasattr(verify, "repl_approval"),
                        "debug": hasattr(verify, "debug_approval"),
                        "tasks": hasattr(verify, "task_approval"),
                        "preserves_metadata": True,
                        "server": remote,
                        "pin": pin,
                        "expires": int(time.time()) + 600,
                    }
                    mac.save(profile, config)
                elif mode == "sftp":
                    initial.update(
                        servers=[dict(remote, label="Preview")],
                        pins={f"[127.0.0.1]:{server.get_port()}": pin},
                    )
                if kind in ("rv", "cp"):
                    initial.update(agent_endpoint=verify.endpoint, agent_model="duo-review-test")
                if kind in ("tc", "ph", "om", "mq", "smx", "dc", "ct", "ad", "mt", "nt", "tx", "br", "th"):
                    initial.update(agent_endpoint=verify.endpoint, agent_model="duo-card-test")
                if kind == "ap":
                    initial.update(agent_endpoint=verify.endpoint, agent_model="duo-profile-test")
                if carry:
                    initial.update(carry)
                mac.save(settings, initial)
                env = dict(
                    os.environ,
                    SIMCTL_CHILD_ZED_IOS_RECOVERY_ID=run,
                    SIMCTL_CHILD_ZED_IOS_RECOVERY_STAGE=stage,
                )
                log_path = Path(f"logs/preview-{kind}-{mode}.log")
                with closing(await asyncio.to_thread(log_path.open, "w")) as log:
                    for phase, shots in getattr(verify, "phases", [(None, names)]):
                        if phase:
                            if proc:
                                await asyncio.to_thread(sim, "terminate", device, app)
                                await asyncio.wait_for(proc.wait(), 10)
                                marker.unlink()
                                if kind == "th":
                                    initial["agent_profiles"] = json.loads(settings.read_text())["agent_profiles"]
                            verify.prepare(phase, data / f"qa-threads-{run}.sqlite")
                            mac.save(settings, initial)
                            stage = f"tree-{kind}-{mode}-{phase}"
                            marker = data / f"qa-{stage}-{run}.ok"
                            env["SIMCTL_CHILD_ZED_IOS_RECOVERY_STAGE"] = stage
                        proc = await asyncio.create_subprocess_exec(
                            "xcrun",
                            "simctl",
                            "launch",
                            "--console",
                            "--terminate-running-process",
                            device,
                            app,
                            env=env,
                            stdout=log,
                            stderr=asyncio.subprocess.STDOUT,
                        )
                        async with asyncio.timeout(70 if kind in ("task", "debug", "env", "repl", "nb", "ap", "rv", "cp", "ts", "tc", "ph", "om", "mq", "smx", "dc", "ct", "ad", "mt", "nt", "gs", "pd", "ch", "bm", "dl", "tn", "ff") else 45):
                            frames = (
                                {n: path for n, path in zip(names, images) if n in shots}
                                if mode == capture_mode else {}
                            )
                            while not marker.exists():
                                if proc.returncode is not None:
                                    raise RuntimeError(
                                        f"Voir logs/preview-{kind}-{mode}.log"
                                    )
                                if kind == "dl":
                                    for event in ("external", "replace"):
                                        signal = data / f"qa-dl-{event}-{run}.ok"
                                        if signal.exists():
                                            verify.change(event)
                                            signal.unlink()
                                if kind == "ff":
                                    removed = data / f"qa-ff-removed-{run}.ok"
                                    if removed.exists():
                                        verify.remove()
                                        removed.unlink()
                                if kind == "ds":
                                    external = data / f"qa-ds-external-{run}.ok"
                                    if external.exists():
                                        verify.external()
                                        external.unlink()
                                for name, path in list(frames.items()):
                                    if (data / f"qa-{kind}-{name}-{run}.ok").exists():
                                        await asyncio.sleep(0.35)
                                        await asyncio.to_thread(
                                            sim,
                                            "io",
                                            device,
                                            "screenshot",
                                            "--display=" + os.environ.get("ZED_DUO_DISPLAY", "1"),
                                            path,
                                        )
                                        if kind in ("task", "debug", "env", "repl", "nb", "ap", "rv", "cp", "ts", "tc", "ph", "om", "mq", "smx", "dc", "ct", "ad", "mt", "nt", "sw", "eo", "ol", "br", "th", "gp", "ds", "tx", "gl", "gt", "gr", "gh", "gs", "pd", "ch", "bm", "dl", "tn", "ff"):
                                            (data / f"qa-{kind}-{name}-{run}.ok").unlink()
                                        del frames[name]
                                await asyncio.sleep(0.05)
                        if marker.read_text() != "ok":
                            raise RuntimeError(mode + " " + marker.read_text())
                        assert not frames
                    if carry is not None:
                        saved = json.loads(settings.read_text())
                        for key in carry:
                            carry[key] = saved[key]
                    if kind in ("env", "ap") and mode == "mac":
                        await asyncio.to_thread(sim, "terminate", device, app)
                        await asyncio.wait_for(proc.wait(), 10)
                        saved = json.loads(settings.read_text())
                        key = "python_toolchains" if kind == "env" else "agent_profiles"
                        choices = saved[key]
                        assert len(choices) == 1
                        if kind == "env":
                            assert next(iter(choices.values()))["active"]["directory"] == "outils/texte"
                        # Restore the actual saved preferences under the same test identity.
                        mac.save(settings, dict(initial, **{key: choices}))
                        marker.unlink()
                        stage = f"tree-{kind}-resume"
                        marker = data / f"qa-{stage}-{run}.ok"
                        env["SIMCTL_CHILD_ZED_IOS_RECOVERY_STAGE"] = stage
                        proc = await asyncio.create_subprocess_exec(
                            "xcrun", "simctl", "launch", "--console", device, app,
                            env=env, stdout=log, stderr=asyncio.subprocess.STDOUT)
                        async with asyncio.timeout(35):
                            while not marker.exists():
                                if proc.returncode is not None:
                                    raise RuntimeError(kind + " resume failed")
                                await asyncio.sleep(.1)
                        if marker.read_text() != "ok":
                            raise RuntimeError(kind + " resume " + marker.read_text())
                    if proc.returncode is None:
                        # The console pipe can lag behind the marker file, so stop the app before reading its log.
                        await asyncio.to_thread(sim, "terminate", device, app)
                        await asyncio.wait_for(proc.wait(), 10)
                    verify(mode)
    finally:
        if config and profile.exists() and json.loads(profile.read_text()) == config:
            profile.unlink()
        for path in data.glob(f"qa-{kind}-*-{run}.ok"):
            path.unlink()
        marker.unlink(missing_ok=True)
        settings.unlink(missing_ok=True)
        for path in data.glob(f"qa-threads-{run}.sqlite*"):
            path.unlink()
        shutil.rmtree(local)
        shutil.rmtree(data / f"qa-recovery-{run}", ignore_errors=True)


def run(kind, names, fixture, *, capture_mode="local", carry=None):
    os.umask(0o077)
    name, device = mac.selected_device(mac.BASE, ["qa"])
    if name != "qa" or device != sys.argv[1]:
        raise RuntimeError("Duo QA distinct requis")
    with (mac.BASE / "logs/qa-sftp.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        # Reinstalling relocates the container, including other runs' test files.
        # Hold the shared QA lock before touching the installed application.
        sim("install", device, str(mac.BASE / "build/Zed.app"))
        for mode in ("local", "mac", "sftp"):
            asyncio.run(
                run_preview(
                    device,
                    mode,
                    sys.argv[2:],
                    kind,
                    names,
                    fixture,
                    capture_mode,
                    carry,
                )
            )
