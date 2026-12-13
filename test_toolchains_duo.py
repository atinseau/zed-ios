"""Exercise the actual Python picker, diagnostics and paired commands in the simulator."""
from pathlib import Path
from test_preview_project import run
from test_toolchains import prepare, SOURCE, OTHER


def fixture(root):
    prepare(root)
    approvals = []
    config = (root / ".zed/tasks.json").read_bytes()
    expected = [".venv", OTHER, OTHER]

    async def approve(request):
        assert request["program"] == "/bin/sh" and request["args"] == ["-c", "python main.py"]
        assert Path(request["cwd"]).resolve() == root.resolve()
        assert (root / "main.py").read_text() == SOURCE
        assert (root / ".zed/tasks.json").read_bytes() == config
        target = root / expected[len(approvals)]
        env = request["env"]
        assert Path(env["VIRTUAL_ENV"]).resolve() == target.resolve()
        assert Path(env["PATH"].split(":")[0]).resolve() == (target / "bin").resolve()
        assert env["CHOSEN"] == env["ZED_CUSTOM_PYTHON_ACTIVE_ZED_TOOLCHAIN"] == str(target / "bin/python")
        approvals.append(expected[len(approvals)])
        return True

    def verify(mode):
        assert approvals == (expected if mode == "mac" else []), approvals
        assert (root / "main.py").read_text() == SOURCE
        assert (root / ".zed/tasks.json").read_bytes() == config
        result = ("SSH · touch · add · two venvs · basedpyright · stale cleared · task · 42 · bleu · restart · arrows · forget · reset"
                  if approvals else "unpaired · no execution")
        print("ZED_TOOLCHAIN_OK", mode, "GPUI · keys · Python ·", result, flush=True)

    verify.task_approval = approve
    return verify


if __name__ == "__main__":
    run("env", ("number", "text", "diagnostics", "output"), fixture, capture_mode="mac")
