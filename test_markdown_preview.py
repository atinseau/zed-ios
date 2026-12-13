"""Exercise the GPUI preview in disposable local, paired and manual workspaces."""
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

import asyncssh
import mac_login as mac
from test_remote_resume import sim, wait

GUIDE = """# Carnet de bord

- [ ] Relire le guide
- [x] Tester la synchronisation

## Démarrage

Ouvrir le **projet** et lancer `cargo test`.

```rust
fn main() {
    println!("Bonjour, Duo !");
}
```

| Module | État |
| --- | --- |
| Éditeur | Prêt |
| Aperçu | En cours |

[Annexe](notes%20duo.md#annexe) · [Fin](#fin)

![hors ligne](https://example.invalid/never.png)

""" + "".join(f"### Étape {i}\n\nPréparer la version {i}.\n\n" for i in range(1,21)) + "## Fin\n\nTerminé.\n"


async def run_preview(device, mode, images):
    app = "org.local.zed.ios"
    data = mac.app_data(device)
    pub = data / "id_ed25519.pub"
    profile = data / "mac.json"
    if profile.exists():
        raise RuntimeError("Profil existant sur le Duo QA")
    if not pub.exists():
        sim("launch", "--terminate-running-process", device, app)
        await wait(pub)
    run = str(uuid.uuid4())
    settings = data / f"qa-settings-{run}.json"
    stage = "tree-md-" + mode
    marker = data / f"qa-{stage}-{run}.ok"
    local = data.parents[2] / "Documents" / f"QA-{run}"
    local.mkdir()
    config = None
    proc = None
    try:
        (local / "duo.txt").write_text("local\n")
        initial = dict(recent=[local.name, "duo.txt"], open_tabs=["duo.txt"])
        with tempfile.TemporaryDirectory() as folder:
            root = local if mode == "local" else Path(folder)
            docs = root / "docs"
            docs.mkdir()
            main = docs / "guide.md"
            original = GUIDE.replace("\n","\r\n").encode()
            main.write_bytes(original)
            more = docs / "notes duo.md"
            more.write_text("# Annexe\n\nÉté 🦀\n")
            host = asyncssh.generate_private_key("ssh-ed25519")
            async with await mac.start(root,asyncssh.read_public_key(pub),host,root.lstat()) as server:
                remote = dict(host="127.0.0.1",port=server.get_port(),user="duo",label="Ce Mac",root="/")
                pin = host.get_fingerprint("sha256")
                if mode == "mac":
                    config = dict(project_id=mac.project_id(root.lstat()),preserves_metadata=True,server=remote,pin=pin,expires=int(time.time())+600)
                    mac.save(profile,config)
                elif mode=="sftp":
                    initial.update(servers=[dict(remote,label="Preview")],pins={f"[127.0.0.1]:{server.get_port()}":pin})
                mac.save(settings,initial)
                env = dict(os.environ,SIMCTL_CHILD_ZED_IOS_RECOVERY_ID=run,SIMCTL_CHILD_ZED_IOS_RECOVERY_STAGE=stage)
                with open(f"logs/preview-{mode}.log","w") as log:
                    proc = subprocess.Popen(["xcrun","simctl","launch","--console","--terminate-running-process",device,app],env=env,stdout=log,stderr=subprocess.STDOUT)
                    async with asyncio.timeout(45):
                        frames = dict(zip(("single","side"),images)) if mode=="local" else {}
                        while not marker.exists():
                            if proc.poll() is not None:
                                raise RuntimeError(f"Voir logs/preview-{mode}.log")
                            for name,path in list(frames.items()):
                                if (data / f"qa-md-{name}-{run}.ok").exists():
                                    await asyncio.sleep(.35)
                                    sim("io",device,"screenshot","--display=1",path)
                                    del frames[name]
                            await asyncio.sleep(.05)
                    if marker.read_text()!="ok":
                        raise RuntimeError(mode+" "+marker.read_text())
                    assert not frames
                    assert main.read_bytes()==original and more.read_text()=="# Annexe\n\nÉté 🦀\n"
                    print("ZED_MARKDOWN_OK",mode,"GPUI · portrait · size matrix · live · touch · source · tasks · undo · side · follow · scroll · links · blocked · CRLF unchanged",flush=True)
    finally:
        if proc and proc.poll() is None:
            subprocess.run(["xcrun","simctl","terminate",device,app],check=False)
            proc.wait(timeout=10)
        if config and profile.exists() and json.loads(profile.read_text())==config:
            profile.unlink()
        for path in data.glob(f"qa-md-*-{run}.ok"):
            path.unlink()
        marker.unlink(missing_ok=True)
        settings.unlink(missing_ok=True)
        shutil.rmtree(local)
        shutil.rmtree(data / f"qa-recovery-{run}",ignore_errors=True)


if __name__=="__main__":
    os.umask(0o077)
    name,device=mac.selected_device(mac.BASE,["qa"])
    if name!="qa" or device!=sys.argv[1]:
        raise RuntimeError("Duo QA distinct requis")
    with (mac.BASE/"logs/qa-sftp.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for mode in ("local","mac","sftp"):
            asyncio.run(run_preview(device,mode,sys.argv[2:]))
