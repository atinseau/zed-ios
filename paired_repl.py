"""Opt-in Jupyter over a paired SSH channel. One kernel per connection."""
import asyncio
from contextlib import suppress
import json
import os
from pathlib import Path
import re
import secrets
import signal
import sys
import tempfile

from paired_tasks import Refused


async def receive(reader):
    size = int.from_bytes(await reader.readexactly(4), "big")
    if not 0 < size <= 65536:
        raise Refused("Taille de cellule invalide.")
    request = json.loads(await reader.readexactly(size))
    if not isinstance(request, dict):
        raise Refused("Commande invalide.")
    return request


def validate(req):
    cells, name = req.get("cells"), req.get("path")
    if (set(req) != {"op", "path", "cells"} or req["op"] != "run"
            or not isinstance(cells, list) or not 1 <= len(cells) <= 32
            or not all(isinstance(s, str) and s.strip() and "\0" not in s for s in cells)
            or not isinstance(name, str) or not name.lower().endswith((".py", ".ipynb"))
            or Path(name).is_absolute() or ".." in Path(name).parts or "\0" in name):
        raise Refused("Sélection Python invalide.")
    for cell in cells:
        cell.encode()
    return cells


class Kernel:
    def __init__(self, root, identity, lock, approve, send):
        self.root, self.identity, self.lock = root, identity, lock
        self.approve, self.send = approve, send
        self.proc = self.client = self.temp = None
        self.running = self.interrupted = False

    def check_root(self):
        if not os.path.samestat(self.root.lstat(), self.identity):
            raise Refused("Le projet a changé.")

    async def close(self):
        if self.client:
            self.client.stop_channels()
            self.client = None
        if self.proc:
            with suppress(ProcessLookupError):
                os.killpg(self.proc.pid, signal.SIGKILL)
            await self.proc.wait()
            self.proc = None
        if self.temp:
            self.temp.cleanup()
            self.temp = None

    async def start(self):
        from jupyter_client import AsyncKernelClient
        from jupyter_client.connect import write_connection_file

        # Short private Unix socket names also fit macOS sockaddr_un.
        self.temp = tempfile.TemporaryDirectory(prefix="duo-", dir="/tmp")
        runtime = self.temp.name
        config = runtime + "/kernel.json"
        write_connection_file(config, ip=runtime + "/k", transport="ipc",
                              key=secrets.token_hex(32).encode())
        self.check_root()
        spawn = asyncio.create_task(asyncio.create_subprocess_exec(
            sys.executable, "-I", "-m", "ipykernel_launcher", "-f", config,
            cwd=self.root, start_new_session=True,
            env=dict(HOME=runtime, IPYTHONDIR=runtime, JUPYTER_RUNTIME_DIR=runtime,
                     PATH=os.environ.get("PATH", os.defpath), LANG="en_US.UTF-8"),
            stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL))
        try:
            self.proc = await asyncio.shield(spawn)
        except asyncio.CancelledError:
            self.proc = await spawn
            raise
        self.client = AsyncKernelClient(connection_file=config)
        self.client.load_connection_file()
        self.client.start_channels(stdin=False)
        await self.client.wait_for_ready(timeout=20)

    async def execute(self, index, code, notebook=False):
        msg_id = self.client.execute(code, allow_stdin=False, stop_on_error=True)
        records = []
        remaining = 128 * 1024
        failed = False
        pending_clear = False
        sent_image = False
        for _ in range(4096):
            msg = await self.client.get_iopub_msg()
            if msg["parent_header"].get("msg_id") != msg_id:
                continue
            kind, body = msg["msg_type"], msg["content"]
            if kind == "status" and body["execution_state"] == "idle":
                break
            if kind == "status" and body["execution_state"] == "busy":
                self.running = True
                await self.send(kind="running", index=index)
            if kind == "clear_output":
                pending_clear = body.get("wait", False)
                if not pending_clear:
                    if notebook:
                        records.clear()
                    else:
                        await self.send(kind="clear", index=index)
                    sent_image = False
                continue
            image = None
            if kind == "stream":
                text = body["text"]
            elif kind in ("execute_result", "display_data", "update_display_data"):
                data = body["data"]
                image = data.get("image/png")
                text = data.get("text/plain", "[Résultat riche]") + "\n"
                if (not isinstance(image, str) or not image.isascii() or len(image) > 524288
                        or sent_image and not pending_clear):
                    image = None
            elif kind == "error":
                text = "\n".join(body["traceback"]) + "\n"
                failed = True
            else:
                continue
            if pending_clear:
                if notebook:
                    records.clear()
                else:
                    await self.send(kind="clear", index=index)
                pending_clear = False
                sent_image = False
            if notebook:
                def plain(s):
                    return re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", s)
                if kind == "stream":
                    entry = dict(output_type="stream", name=body["name"], text=plain(text))
                elif kind == "error":
                    entry = dict(output_type="error", ename=body["ename"], evalue=body["evalue"],
                                 traceback=[plain(s) for s in body["traceback"]])
                else:
                    # Only inert representations are written back to the notebook.
                    entry = dict(output_type="display_data", metadata={}, data={})
                    if "text/plain" in data:
                        entry["data"]["text/plain"] = plain(data["text/plain"])
                    if image:
                        entry["data"]["image/png"] = image
                        sent_image = True
                    if not entry["data"]:
                        entry["data"]["text/plain"] = "[Résultat riche non pris en charge]"
                    if kind == "execute_result":
                        entry.update(output_type=kind, execution_count=body["execution_count"])
                remaining -= len(text.encode())
                if remaining < 0 or len(records) >= 512:
                    raise Refused("Trop de sorties dans la cellule.")
                records.append(entry)
                continue
            if image:
                await self.send(kind="image", index=index, png=image)
                sent_image = True
                if text.strip() in ("<IPython.core.display.Image object>", "<IPython.display.Image object>"):
                    continue
            text = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", text)
            remaining -= len(text.encode())
            if remaining < 0:
                raise Refused("Sortie supérieure à 128 Kio. Noyau arrêté.")
            await self.send(kind="output", index=index, text=text, error=failed)
        else:
            raise Refused("Trop de messages Jupyter.")
        self.running = False
        while True:
            reply = await self.client.get_shell_msg()
            if reply["parent_header"].get("msg_id") == msg_id:
                break
        if notebook:
            if len(json.dumps(records, ensure_ascii=False).encode()) > 800 * 1024:
                raise Refused("Résultat de cellule trop volumineux.")
            await self.send(kind="record", index=index,
                            count=reply["content"]["execution_count"], outputs=records)
        return not failed and reply["content"]["status"] == "ok"

    async def run(self, req):
        cells = validate(req)
        self.check_root()
        if self.lock.locked():
            raise Refused("Une autre exécution est déjà en cours sur le Mac.")
        async with self.lock:
            await self.send(kind="approval")
            async with asyncio.timeout(90):
                accepted = await self.approve(dict(
                    program=sys.executable, kernel="ipykernel", cwd=str(self.root),
                    path=req["path"], cells=cells, existing_session=self.client is not None))
            if not accepted:
                await self.send(kind="denied", active=self.client is not None)
                return
            self.check_root()
            if self.client is None:
                await self.send(kind="starting")
                await self.start()
            self.interrupted = False
            for index, code in enumerate(cells):
                async with asyncio.timeout(120):
                    success = await self.execute(index, code, req["path"].lower().endswith(".ipynb"))
                if not success or self.interrupted:
                    break
            await self.send(kind="idle", interrupted=self.interrupted)

    async def handle(self, reader):
        job = request = None
        try:
            while True:
                if request is None:
                    request = asyncio.create_task(receive(reader))
                pending = [request, job] if job else [request]
                await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
                if job and job.done():
                    job.result()
                    job = None
                if not request.done():
                    continue
                req = request.result()
                request = None
                if req == {"op": "shutdown"}:
                    return
                if req == {"op": "interrupt"}:
                    if job and self.running:
                        self.interrupted = True
                        self.proc.send_signal(signal.SIGINT)
                    continue
                if job:
                    raise Refused("Exécution en cours.")
                if req == {"op": "restart"}:
                    await self.close()
                    await self.send(kind="reset")
                    continue
                job = asyncio.create_task(self.run(req))
        finally:
            jobs = [j for j in (job, request) if j]
            for j in jobs:
                j.cancel()
            await asyncio.gather(*jobs, return_exceptions=True)
            await self.close()


async def serve(process, root, identity, lock, approve):
    async def send(**frame):
        data = json.dumps(frame, ensure_ascii=False).encode()
        process.stdout.write(len(data).to_bytes(4, "big") + data)
        await process.stdout.drain()

    kernel = Kernel(root, identity, lock, approve, send)
    try:
        async with asyncio.timeout(1800):
            await kernel.handle(process.stdin)
        await send(kind="stopped")
    except (asyncio.IncompleteReadError, BrokenPipeError, ConnectionError):
        pass
    except Exception as error:
        message = str(error) if isinstance(error, Refused) else "Session Jupyter interrompue."
        if isinstance(error, TimeoutError):
            message = "Délai Jupyter dépassé."
        await send(kind="error", text=message)
    finally:
        process.exit(0)
