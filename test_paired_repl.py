"""Jupyter integration through a temporary paired SSH transport."""
import asyncio
import json
import os
import unittest

import asyncssh
import mac_login
import test_paired_tasks


class ReplTests(unittest.IsolatedAsyncioTestCase):
    asyncSetUp = test_paired_tasks.TaskTests.asyncSetUp

    async def connect(self, confirm):
        server = await mac_login.start(self.root, self.client.convert_to_public(), self.host,
                                       repl_approval=confirm)
        self.addAsyncCleanup(server.wait_closed)
        self.addCleanup(server.close)
        conn = await asyncssh.connect(
            "127.0.0.1", server.get_port(), username="duo", config=None,
            known_hosts=([self.host.convert_to_public()], [], []),
            client_keys=[self.client], agent_path=None)
        self.addAsyncCleanup(conn.wait_closed)
        self.addCleanup(conn.close)
        return conn

    async def begin(self):
        self.ch = await self.conn.create_process(subsystem="zed-repl", encoding=None)

    def send(self, op="run", **data):
        buf = json.dumps(dict(op=op, **data)).encode()
        self.ch.stdin.write(len(buf).to_bytes(4, "big") + buf)

    async def until(self, kind):
        frames = []
        async with asyncio.timeout(30):
            while True:
                n = int.from_bytes(await self.ch.stdout.readexactly(4), "big")
                frame = json.loads(await self.ch.stdout.readexactly(n))
                frames.append(frame)
                if frame["kind"] == kind:
                    return frames
                self.assertNotIn(frame["kind"], ("error", "denied", "idle", "stopped"), frames)

    async def execute(self, *cells):
        self.send(path="notes.py", cells=cells)
        events = await self.until("idle")
        self.assertEqual(events[0]["kind"], "approval")
        return "".join(x.get("text", "") for x in events)

    async def test_repl_requires_opt_in_and_explicit_approval(self):
        denied = await self.connect(None)
        with self.assertRaises(asyncssh.ChannelOpenError):
            await denied.create_process(subsystem="zed-repl")
        await self.begin()
        self.send(path="notes.py", cells=["open('forbidden','w')"])
        self.assertFalse((await self.until("denied"))[-1]["active"])
        self.assertFalse((self.root / "forbidden").exists())
        self.send(path="../outside.py", cells=["1"])
        await self.until("error")
        self.assertEqual(len(self.requested), 1)

    async def test_notebook_batch_and_error(self):
        self.accept = True
        await self.begin()
        self.send(path="exemple.ipynb", cells=[
            "x=40", "print('été')\nx+2", "1/0", "open('unreached','w')"])
        events = await self.until("idle")
        results = [f for f in events if f["kind"] == "record"]
        self.assertEqual([(r["index"], r["count"]) for r in results], [(0, 1), (1, 2), (2, 3)])
        self.assertEqual(results[0]["outputs"], [])
        stream, value = results[1]["outputs"]
        self.assertEqual(stream, dict(output_type="stream", name="stdout", text="été\n"))
        self.assertEqual(value["data"], {"text/plain": "42"})
        self.assertEqual(value["execution_count"], 2)
        self.assertEqual(results[2]["outputs"][0]["ename"], "ZeroDivisionError")
        self.assertFalse((self.root / "unreached").exists())
        self.send("shutdown")
        await self.until("stopped")

    async def test_notebook_mime_and_clear(self):
        self.accept = True
        await self.begin()
        self.send(path="file.ipynb", cells=[
            "from IPython.display import display, clear_output\nprint(0)\nclear_output(wait=True)\n"
            "display({'text/plain':'texte','text/html':'<b>texte</b>'},raw=True)"])
        results = [f for f in await self.until("idle") if f["kind"] == "record"]
        self.assertEqual(results[0]["outputs"], [
            dict(output_type="display_data", metadata={}, data={"text/plain":"texte"})])
        self.send("shutdown")
        await self.until("stopped")

    async def test_repl_state_clear_error_restart(self):
        self.accept = True
        await self.begin()
        self.assertEqual(await self.execute("v = 40", "print('été')", "v + 2"), "été\n42\n")
        self.accept = False
        self.send(path="notes.py", cells=["v = 5"])
        self.assertTrue((await self.until("denied"))[-1]["active"])
        self.accept = True
        self.assertEqual(await self.execute("v"), "40\n")
        self.send(path="notes.py", cells=["from IPython.display import clear_output\nclear_output()\nv"])
        self.assertIn("clear", [x["kind"] for x in await self.until("idle")])
        self.assertIn("ZeroDivisionError", await self.execute("1/0", "v = 6"))
        self.assertEqual(await self.execute("v"), "40\n")
        self.send("restart")
        await self.until("reset")
        self.assertIn("NameError", await self.execute("v"))
        self.send("shutdown")
        await self.until("stopped")
        self.assertEqual(len(self.requested), 7)

    async def test_repl_disconnect_cancels_pending_approval(self):
        started = asyncio.Event()
        cancelled = asyncio.Event()

        async def hold(request):
            started.set()
            try:
                await asyncio.Future()
            finally:
                cancelled.set()

        self.conn = await self.connect(hold)
        await self.begin()
        self.send(path="notes.py", cells=["open('forbidden','w')"])
        await self.until("approval")
        await asyncio.wait_for(started.wait(), 3)
        first = self.ch
        await self.begin()
        self.send(path="notes.py", cells=["1"])
        self.assertIn("en cours", (await self.until("error"))[-1]["text"])
        first.stdin.write_eof()
        await asyncio.wait_for(cancelled.wait(), 3)
        await asyncio.wait_for(first.wait_closed(), 3)
        self.assertFalse((self.root / "forbidden").exists())

    async def test_repl_recheck_project_after_approval(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as sibling:
            original = Path(sibling) / "original"

            async def replace(request):
                self.root.rename(original)
                self.root.mkdir()
                return True

            self.conn = await self.connect(replace)
            await self.begin()
            self.send(path="notes.py", cells=["open('forbidden','w')"])
            self.assertIn("changé", (await self.until("error"))[-1]["text"])
            self.assertFalse((self.root / "forbidden").exists())
            self.assertFalse((original / "forbidden").exists())

    async def test_repl_interrupt_and_disconnect(self):
        self.accept = True
        await self.begin()
        pid = int(await self.execute("import os\nos.getpid()"))
        self.send(path="notes.py", cells=["import time\ntime.sleep(60)"])
        await self.until("running")
        await asyncio.sleep(.2)
        self.send("interrupt")
        frames = await self.until("idle")
        self.assertTrue(frames[-1]["interrupted"])
        self.assertIn("KeyboardInterrupt", str(frames))
        self.assertEqual(int(await self.execute("os.getpid()")), pid)
        self.ch.stdin.write_eof()
        await asyncio.wait_for(self.ch.wait_closed(), 8)
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)


async def terminal_roundtrip():
    from pathlib import Path
    import tempfile
    import paired_tasks

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        host = asyncssh.generate_private_key("ssh-ed25519")
        client = asyncssh.generate_private_key("ssh-ed25519")
        async with await mac_login.start(
                root, client.convert_to_public(), host,
                repl_approval=paired_tasks.confirm) as server:
            async with asyncssh.connect(
                    "127.0.0.1", server.get_port(), username="duo", config=None,
                    known_hosts=([host.convert_to_public()], [], []),
                    client_keys=[client], agent_path=None) as conn:
                probe = ReplTests()
                probe.conn = conn
                await probe.begin()
                probe.send(path="notes.py", cells=["open('forbidden','w') # \x1b[31m"])
                await probe.until("denied")
                assert not (root / "forbidden").exists()
                assert await probe.execute("40 + 2 # \x1b[31m") == "42\n"
                probe.send("shutdown")
                await probe.until("stopped")


class MacReplConfirmationTests(unittest.TestCase):
    def test_repl_approval_on_private_tty(self):
        test_paired_tasks.exercise_private_tty(self, "test_paired_repl", (False, True))
