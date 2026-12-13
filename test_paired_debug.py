"""Launch a synthetic, symbolized Mach-O via the opt-in paired DAP service."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import asyncssh
import mac_login
from paired_debug import read_frame

SOURCE = "#include <stdio.h>\n#include <unistd.h>\n\nstatic int plus(int n) {\n    int delta = 2;\n    return n + delta;\n}\n\nint main(int argc, char **argv) {\n    int input = 40, total = 0;\n    total = plus(input);\n    printf(\"Total = %d\\n\", total);\n    if (argc > 1) {\n        FILE *f = fopen(\"child.pid\", \"w\");\n        fprintf(f, \"%d\", getpid());\n        fclose(f);\n        sleep(30);\n    }\n    return 0;\n}\n"


def prepare(root):
    (root / ".zed").mkdir()
    config = [dict(label="Calcul", adapter="LLDB", request="launch",
                   program="$ZED_WORKTREE_ROOT/demo", cwd="$ZED_WORKTREE_ROOT", args=[])]
    content = "// Duo · LLDB\n" + json.dumps(config, ensure_ascii=False)[:-1] + ",\n]"
    (root / ".zed/debug.json").write_text(content)
    (root / "demo.c").write_text(SOURCE)
    subprocess.run(["/usr/bin/xcrun", "clang", "-target", "arm64-apple-macos14.0",
                    "-g", "-O0", "demo.c", "-o", "demo"], cwd=root, check=True,
                   env={k: v for k, v in os.environ.items() if k != "IPHONEOS_DEPLOYMENT_TARGET"})
    return dict(program=config[0]["program"], cwd=config[0]["cwd"], args=[], env={},
                revision=hashlib.sha256(content.encode()).hexdigest(), entry=False,
                breakpoints={"demo.c": [11]})


async def write(channel, packet):
    data = json.dumps(packet).encode()
    channel.stdin.write(len(data).to_bytes(4, "big") + data)


class DebugTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.request = await asyncio.to_thread(prepare, self.root)
        self.allowed = False
        self.approvals = []

        async def confirm(req):
            self.approvals.append(req)
            return self.allowed and req["program"] == str(self.root / "demo")

        self.conn = await self.connect(confirm)

    async def connect(self, confirm):
        host = asyncssh.generate_private_key("ssh-ed25519")
        client = asyncssh.generate_private_key("ssh-ed25519")
        server = await mac_login.start(self.root, client.convert_to_public(), host,
                                       debug_approval=confirm)
        self.addAsyncCleanup(server.wait_closed)
        self.addCleanup(server.close)
        conn = await asyncssh.connect("127.0.0.1", server.get_port(), username="duo",
                                        known_hosts=([host.convert_to_public()], [], []),
                                        client_keys=[client], config=None, agent_path=None)
        self.addAsyncCleanup(conn.wait_closed)
        self.addCleanup(conn.close)
        return conn

    async def start(self, **kw):
        self.channel = await self.conn.create_process(subsystem="zed-debug", encoding=None)
        await write(self.channel, dict(self.request, **kw))
        self.output = ""

    async def wait(self, kind):
        async with asyncio.timeout(22):
            while True:
                event = await read_frame(self.channel.stdout)
                if event["kind"] == "output":
                    self.output += event["text"]
                if event["kind"] == kind:
                    return event
                self.assertNotIn(event["kind"], ("error", "finished", "stopped"), event)

    async def test_debug_disabled_deny_and_invalid_program(self):
        disabled = await self.connect(None)
        with self.assertRaises(asyncssh.ChannelOpenError):
            await disabled.create_process(subsystem="zed-debug")
        await self.start()
        self.assertIn("refusé", (await self.wait("error"))["text"])
        (self.root / "link").symlink_to(self.root / "demo")
        for bad in (dict(program="link"), dict(program="/bin/echo"), dict(cwd=".."),
                    dict(revision="old"), dict(breakpoints={"../bad": [1]}), dict(request="attach")):
            await self.start(**bad)
            await self.wait("error")
        self.assertEqual(len(self.approvals), 1)

    async def test_debug_launch_frames_variables_step_and_exit(self):
        self.allowed = True
        await self.start()
        before = await self.wait("snapshot")
        self.assertEqual(before["frames"][0]["line"], 11)
        self.assertEqual(before["frames"][0]["path"], "demo.c")
        self.assertIn(("input", "40"), [(v["name"], v["value"]) for v in before["variables"]])
        await write(self.channel, dict(epoch=0, op="continue"))
        await self.wait("notice")
        await write(self.channel, dict(epoch=before["epoch"], op="stepIn"))
        inside = await self.wait("snapshot")
        self.assertEqual(inside["frames"][0]["name"], "plus")
        self.assertEqual(inside["frames"][1]["name"], "main")
        await write(self.channel, dict(epoch=inside["epoch"], op="frame", id=inside["frames"][1]["id"]))
        caller = await self.wait("snapshot")
        self.assertIn(("input", "40"), [(v["name"], v["value"]) for v in caller["variables"]])
        await write(self.channel, dict(epoch=inside["epoch"], op="stepOut"))
        after = await self.wait("snapshot")
        if after["frames"][0]["line"] == 11:
            await write(self.channel, dict(epoch=after["epoch"], op="next"))
            after = await self.wait("snapshot")
        self.assertIn(("total", "42"), [(v["name"], v["value"]) for v in after["variables"]])
        await write(self.channel, dict(epoch=after["epoch"], op="continue"))
        self.assertEqual((await self.wait("finished"))["code"], 0)
        self.assertIn("Total = 42", self.output)
        await self.channel.wait_closed()

    async def test_debug_pause_and_disconnect(self):
        self.allowed = True
        await self.start(args=["wait"], breakpoints={})
        await self.wait("running")
        path = self.root / "child.pid"
        async with asyncio.timeout(10):
            while not path.exists() or not path.stat().st_size:
                await asyncio.sleep(.05)
        pid = int(path.read_text())
        await write(self.channel, dict(epoch=0, op="pause"))
        paused = await self.wait("snapshot")
        self.assertTrue(paused["frames"])
        self.channel.close()
        await self.channel.wait_closed()
        async with asyncio.timeout(8):
            while True:
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    break
                await asyncio.sleep(.08)

    async def test_debug_live_breakpoints_and_stop(self):
        self.allowed = True
        await self.start()
        before = await self.wait("snapshot")
        await write(self.channel, dict(epoch=before["epoch"], op="points", points={"demo.c": [12]}))
        await self.wait("updated")
        await write(self.channel, dict(epoch=before["epoch"], op="continue"))
        self.assertEqual((await self.wait("snapshot"))["frames"][0]["line"], 12)
        await write(self.channel, dict(op="stop"))
        await self.wait("stopped")
        await self.channel.wait_closed()


async def terminal_roundtrip():
    import paired_tasks

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        req = prepare(root)
        req.update(breakpoints={}, env={"DISPLAY_TEST": "test\x1b[31m"})
        host = asyncssh.generate_private_key("ssh-ed25519")
        client = asyncssh.generate_private_key("ssh-ed25519")
        async with await mac_login.start(
                root, client.convert_to_public(), host,
                debug_approval=paired_tasks.confirm) as server:
            async with asyncssh.connect(
                    "127.0.0.1", server.get_port(), username="duo", config=None,
                    known_hosts=([host.convert_to_public()], [], []),
                    client_keys=[client], agent_path=None) as conn:
                probe = DebugTests()
                probe.conn, probe.request = conn, req
                await probe.start()
                assert "refusé" in (await probe.wait("error"))["text"]
                await probe.channel.wait_closed()
                await probe.start()
                assert (await probe.wait("finished"))["code"] == 0
                assert "Total = 42" in probe.output
                await probe.channel.wait_closed()


class MacDebugConfirmationTests(unittest.TestCase):
    def test_debug_approval_on_private_tty(self):
        from test_paired_tasks import exercise_private_tty
        exercise_private_tty(self, "test_paired_debug", (False, True))


if __name__ == "__main__":
    unittest.main()
