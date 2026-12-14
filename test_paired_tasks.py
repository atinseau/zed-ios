"""Real loopback SSH sessions and isolated synthetic commands only."""
import asyncio
import json
import os
import pty
import re
import select
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest

import asyncssh
import mac_login


class TaskTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.config = self.root / ".zed/tasks.json"
        self.config.parent.mkdir()
        self.config.write_text("[]")
        self.requested = []
        self.accept = False

        async def confirm(request):
            self.requested.append(request)
            return self.accept

        self.client = asyncssh.generate_private_key("ssh-ed25519")
        self.host = asyncssh.generate_private_key("ssh-ed25519")
        self.conn = await self.connect(confirm)

    async def connect(self, confirm):
        server = await mac_login.start(self.root, self.client.convert_to_public(), self.host,
                                       task_approval=confirm)
        self.addAsyncCleanup(server.wait_closed)
        self.addCleanup(server.close)
        conn = await asyncssh.connect(
            "127.0.0.1", server.get_port(), username="duo", config=None,
            known_hosts=([self.host.convert_to_public()], [], []),
            client_keys=[self.client], agent_path=None)
        self.addAsyncCleanup(conn.wait_closed)
        self.addCleanup(conn.close)
        return conn

    async def begin(self, request):
        channel = await self.conn.create_process(subsystem="zed-tasks", encoding=None)
        payload = json.dumps(request).encode()
        channel.stdin.write(len(payload).to_bytes(4, "big") + payload)
        return channel

    async def event(self, channel):
        async with asyncio.timeout(5):
            n = int.from_bytes(await channel.stdout.readexactly(4), "big")
            return json.loads(await channel.stdout.readexactly(n))

    async def invocation(self, command):
        catalog = (await self.event(await self.begin("catalog")))["catalog"]
        return dict(args=["-c", command], program="/bin/sh", env={"NAME": "Été 🍎"},
                    revision=catalog["revision"], cwd=catalog["root"])

    async def test_tasks_disabled_and_no_shell(self):
        disabled = await self.connect(None)
        with self.assertRaises(asyncssh.ChannelOpenError):
            await disabled.create_process(subsystem="zed-tasks")
        with self.assertRaises(asyncssh.ChannelOpenError):
            await self.conn.create_process("echo ignored")

    async def test_tasks_deny_and_stale(self):
        req = await self.invocation("touch result")
        c = await self.begin(req)
        self.assertEqual(await self.event(c), {"status": "approval"})
        self.assertIn("refusée", (await self.event(c))["error"])
        self.assertFalse((self.root / "result").exists())
        self.accept = True
        self.assertIn("error", await self.event(await self.begin(dict(req, cwd=".."))))
        self.config.write_text("[ ]")
        self.assertIn("changé", (await self.event(await self.begin(req)))["error"])
        self.assertEqual(self.requested, [req])

    async def test_tasks_recheck_after_confirmation(self):
        req = await self.invocation("touch result")

        async def change(_):
            self.config.write_text("[ ]")
            return True

        self.conn = await self.connect(change)
        channel = await self.begin(req)
        self.assertEqual(await self.event(channel), {"status": "approval"})
        self.assertIn("changé", (await self.event(channel))["error"])
        self.assertFalse((self.root / "result").exists())

    async def test_tasks_no_links(self):
        self.config.unlink()
        self.config.symlink_to(self.root / "other")
        (self.root / "other").write_text("[]")
        self.assertIn("error", await self.event(await self.begin("catalog")))

    async def test_tasks_stream_and_exit(self):
        req = await self.invocation('printf "%s" "$NAME"; sleep 0.15; printf " err" >&2; exit 7')
        self.accept = True
        c = await self.begin(req)
        self.assertEqual(await self.event(c), {"status": "approval"})
        self.assertEqual(await self.event(c), {"status": "running"})
        self.assertEqual(await self.event(c), {"text": "Été 🍎"})
        self.assertEqual(await self.event(c), {"text": " err"})
        self.assertEqual(await self.event(c), {"exit": 7})
        self.assertEqual(self.requested, [req])

    async def test_tasks_output_limit_and_recovery(self):
        self.accept = True
        c = await self.begin(await self.invocation("/usr/bin/yes | /usr/bin/head -c 850000"))
        received = 0
        while True:
            frame = await self.event(c)
            if "error" in frame:
                self.assertIn("512 Kio", frame["error"])
                break
            self.assertNotIn("exit", frame)
            received += len(frame.get("text", "").encode())
        self.assertLessEqual(received, 512 * 1024)
        self.assertGreater(received, 0)
        again = await self.begin(await self.invocation("exit 0"))
        self.assertEqual(await self.event(again), {"status": "approval"})
        self.assertEqual(await self.event(again), {"status": "running"})
        self.assertEqual(await self.event(again), {"exit": 0})

    async def test_tasks_cancel_and_disconnect(self):
        self.accept = True
        for disconnect in (False, True):
            req = await self.invocation('echo $$; sleep 25')
            c = await self.begin(req)
            self.assertEqual(await self.event(c), {"status": "approval"})
            self.assertEqual(await self.event(c), {"status": "running"})
            pid = int((await self.event(c))["text"])
            self.assertIn("déjà", (await self.event(await self.begin(req)))["error"])
            if disconnect:
                c.close()
            else:
                c.stdin.write(b"x")
                self.assertEqual(await self.event(c), {"cancelled": True})
            for _ in range(60):
                try:
                    os.killpg(pid, 0)
                except ProcessLookupError:
                    break
                await asyncio.sleep(.05)
            else:
                self.fail("Le groupe de la tâche est encore actif")


async def terminal_roundtrip():
    import paired_tasks

    for project, folder in (("alpha", "module"), ("bêta", "app test")):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve() / project
            (root / ".zed").mkdir(parents=True)
            (root / ".zed/tasks.json").write_text("[]")
            (root / folder).mkdir()
            host = asyncssh.generate_private_key("ssh-ed25519")
            client = asyncssh.generate_private_key("ssh-ed25519")
            async with await mac_login.start(
                    root, client.convert_to_public(), host,
                    task_approval=paired_tasks.confirm) as server:
                async with asyncssh.connect(
                        "127.0.0.1", server.get_port(), username="duo", config=None,
                        known_hosts=([host.convert_to_public()], [], []),
                        client_keys=[client], agent_path=None) as conn:
                    probe = TaskTests()
                    probe.conn = conn
                    req = await probe.invocation('printf "%s/%s" "$PROJECT" "${PWD##*/}"')
                    req["cwd"] = folder
                    req["env"] = {"PROJECT": project, "DISPLAY_TEST": "test\x1b[31m"}
                    for allow in (False, True):
                        c = await probe.begin(req)
                        assert await probe.event(c) == {"status": "approval"}
                        if allow:
                            assert await probe.event(c) == {"status": "running"}
                            assert await probe.event(c) == {"text": project + "/" + folder}
                            assert await probe.event(c) == {"exit": 0}
                        else:
                            assert "refusée" in (await probe.event(c))["error"]


class MacConfirmationTests(unittest.TestCase):
    def test_tasks_approval_on_private_tty(self):
        # Only the two synthetic printf commands above can reach this private TTY.
        exercise_private_tty(self, "test_paired_tasks", (False, True, False, True))


def exercise_private_tty(case, module, decisions):
    script = """
import asyncio, fcntl, termios
fcntl.ioctl(0, termios.TIOCSCTTY, 0)
from MODULE import terminal_roundtrip
asyncio.run(terminal_roundtrip())
print("confirmed", flush=True)
""".replace("MODULE", module)
    master, slave = pty.openpty()
    child = subprocess.Popen([sys.executable, "-c", script], stdin=slave, stdout=slave,
                             stderr=slave, start_new_session=True)
    os.close(slave)
    try:
        for approve in decisions:
            output = b""
            while b"avec Entr" not in output:
                case.assertTrue(select.select([master], [], [], 15)[0], output)
                chunk = os.read(master, 2048)
                case.assertTrue(chunk, output)
                output += chunk
            case.assertIn(b"\\u001b[31m", output)
            case.assertNotIn(b"\x1b[31m", output)
            if module == "test_paired_repl":
                case.assertIn(b'"kernel": "ipykernel"', output)
                case.assertIn(b'"cells": [', output)
            if module == "test_paired_debug":
                case.assertIn(b'"adapter": "LLDB"', output)
            code = re.search(rb"tapant ([0-9a-f]{6}) ", output)[1]
            os.write(master, (code if approve else b"") + b"\n")
        output = b""
        while b"confirmed" not in output:
            case.assertTrue(select.select([master], [], [], 15)[0], output)
            chunk = os.read(master, 2048)
            case.assertTrue(chunk, output)
            output += chunk
    finally:
        os.close(master)
        try:
            child.wait(timeout=4)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait(timeout=4)
            raise


if __name__ == "__main__":
    unittest.main()
