"""Two real virtual environments in a disposable, paired Mac project."""
import asyncio
import json
import os
from pathlib import Path
import sys
import unittest
import venv

import test_paired_tasks

SOURCE = "from duo_scale import measure\nanswer: int = measure()\nprint(answer)\n"
OTHER = "outils/texte"


def create(root, name, annotation, value):
    directory = root / name
    venv.EnvBuilder(symlinks=True, with_pip=False).create(directory)
    packages = directory / "lib" / ("python%d.%d" % sys.version_info[:2]) / "site-packages"
    (packages / "duo_scale.py").write_text(f"def measure() -> {annotation}:\n    return {value!r}\n")
    return packages


def prepare(root):
    (root / ".zed").mkdir(exist_ok=True)
    (root / "main.py").write_text(SOURCE)
    tasks = [dict(label="Mesurer avec Python", command="python", args=["main.py"],
                  env={"CHOSEN": "$ZED_CUSTOM_PYTHON_ACTIVE_ZED_TOOLCHAIN"},
                  shell={"program": "/bin/sh"})]
    (root / ".zed/tasks.json").write_text(json.dumps(tasks))
    create(root, ".venv", "int", 42)
    return create(root, OTHER, "str", "bleu")


class ToolchainTests(unittest.IsolatedAsyncioTestCase):
    connect = test_paired_tasks.TaskTests.connect
    begin = test_paired_tasks.TaskTests.begin
    event = test_paired_tasks.TaskTests.event
    invocation = test_paired_tasks.TaskTests.invocation

    async def asyncSetUp(self):
        await test_paired_tasks.TaskTests.asyncSetUp(self)
        self.packages = await asyncio.to_thread(prepare, self.root)

    async def query(self, subsystem="zed-toolchains", **query):
        data = json.dumps(query).encode()
        response = await self.conn.run(subsystem=subsystem, encoding=None,
                                       input=len(data).to_bytes(4, "big") + data, timeout=20, check=True)
        self.assertEqual(int.from_bytes(response.stdout[:4], "big"), len(response.stdout) - 4)
        return json.loads(response.stdout[4:])

    async def analysis(self, selection, text=SOURCE, method="diagnostics"):
        return await self.query("zed-navigation", path="main.py", buffers={"main.py": text},
                                method=method, offset=text.index("measure()") + 2, toolchain=selection)

    async def test_toolchain_discovery_and_isolation(self):
        choices = (await self.query())["Ok"]
        self.assertEqual([x["directory"] for x in choices], [".venv"])
        manual, = (await self.query(add=OTHER + "/bin/python"))["Ok"]
        self.assertEqual(manual["directory"], OTHER)
        self.assertIn(manual, (await self.query(selected=OTHER))["Ok"])
        (self.root / "linked").symlink_to(self.root / ".venv")
        for path in ["../.venv", "/bin/python", "linked", "missing", ".git", ".", None]:
            self.assertIn("Err", await self.query(add=path))
        (self.root / OTHER).rename(self.root / "old")
        await asyncio.to_thread(create, self.root, OTHER, "bool", False)
        self.assertIn("Err", await self.analysis(manual))
        request = await self.invocation("python main.py")
        self.assertIn("error", await self.event(await self.begin(dict(request, toolchain=manual))))
        self.assertFalse(self.requested)

    async def test_toolchain_import_types_no_execution(self):
        first, = (await self.query())["Ok"]
        second, = (await self.query(add=OTHER))["Ok"]
        marker = self.root / "executed"
        hook = f"import pathlib; pathlib.Path({str(marker)!r}).touch()\n"
        (self.packages / "startup.pth").write_text(hook)
        (self.packages / "sitecustomize.py").write_text(hook)
        for selection, expected in [(first, False), (second, True), (first, False)]:
            reply = await self.analysis(selection)
            self.assertIn("Ok", reply)
            codes = [h["diagnostic"]["code"] for h in reply["Ok"]["hits"]]
            self.assertNotIn("reportMissingImports", codes)
            self.assertEqual("reportAssignmentType" in codes, expected, codes)
        hover = await self.analysis(second, method="hover")
        self.assertIn("str", hover["Ok"]["description"])
        self.assertFalse(marker.exists())
        self.assertEqual((self.root / "main.py").read_text(), SOURCE)

    async def test_project_diagnostics_python_environment(self):
        default, = (await self.query())["Ok"]
        custom, = (await self.query(add=OTHER))["Ok"]
        for selection, expected in [(default, False), (custom, True)]:
            reply = await self.analysis(selection, method="projectDiagnostics")
            report = reply["Ok"]
            self.assertEqual(report["checked"], {"basedpyright": 1})
            self.assertFalse(report["partial"], report)
            codes = [h["diagnostic"]["code"] for h in report["hits"]]
            self.assertNotIn("reportMissingImports", codes)
            self.assertEqual("reportAssignmentType" in codes, expected, codes)
        self.assertFalse(self.requested)
        self.assertEqual((self.root / "main.py").read_text(), SOURCE)

    async def test_toolchain_rechecked_after_confirmation(self):
        env, = (await self.query(add=OTHER))["Ok"]

        async def change(request):
            self.assertEqual(request["env"]["VIRTUAL_ENV"], str(self.root / OTHER))
            (self.root / OTHER / "pyvenv.cfg").write_text("version = 3.8.0\n")
            return True

        self.conn = await self.connect(change)
        request = await self.invocation("touch should-not-run")
        channel = await self.begin(dict(request, toolchain=env))
        self.assertEqual(await self.event(channel), {"status": "approval"})
        self.assertIn("error", await self.event(channel))
        self.assertFalse((self.root / "should-not-run").exists())

    async def test_toolchain_sources_and_custom_paths(self):
        import paired_toolchains
        env, = (await self.query(add=OTHER))["Ok"]
        self.assertIn(env, (await self.query(custom=[OTHER]))["Ok"])
        self.assertIn("Err", await self.query(custom=["../venv"]))
        (self.packages / "ignored.py").symlink_to(self.root / "main.py")
        (self.packages / "hook.pth").write_text("import sys")
        (self.packages / "helper.pyi").write_text("label: str\n")
        _, files = paired_toolchains.dependencies(self.root, self.root.stat(), env)
        self.assertNotIn(Path("ignored.py"), files)
        self.assertNotIn(Path("hook.pth"), files)
        self.assertEqual(files[Path("helper.pyi")], b"label: str\n")
        self.assertIn("Err", await self.query("zed-navigation", path="main.ts",
                      method="hover", buffers={"main.ts": "x"}, offset=0, toolchain=env))

    async def test_toolchain_runtime_and_approval(self):
        self.accept = True
        for path, output in [(".venv", "42"), (OTHER, "bleu")]:
            selection, = (await self.query(add=path))["Ok"]
            req = await self.invocation('python main.py && "$ZED_CUSTOM_PYTHON_ACTIVE_ZED_TOOLCHAIN" main.py')
            c = await self.begin(dict(req, toolchain=selection))
            text = ""
            while True:
                event = await self.event(c)
                self.assertNotIn("error", event)
                if "exit" in event:
                    self.assertEqual(event["exit"], 0, text)
                    break
                text += event.get("text", "")
            self.assertEqual(text.splitlines(), [output, output])
            env = self.requested[-1]["env"]
            self.assertEqual(env["VIRTUAL_ENV"], str(self.root / path))
            self.assertEqual(env["PATH"].split(os.pathsep)[0], str(self.root / path / "bin"))


if __name__ == "__main__":
    unittest.main()
