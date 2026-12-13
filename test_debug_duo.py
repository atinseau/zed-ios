"""Exercise the GPUI debugger on isolated local, Mac and SFTP projects."""
from test_preview_project import run
from test_paired_debug import prepare


def fixture(root):
    prepare(root)
    files = {path: (root / path).read_bytes() for path in ("demo", "demo.c", ".zed/debug.json")}
    approvals = []

    async def approve(request):
        assert request == dict(adapter="LLDB", program=str(root.resolve() / "demo"),
                               cwd=str(root.resolve()), args=[], env={},
                               stopOnEntry=False, runInTerminal=False)
        assert not approvals
        assert all((root / p).read_bytes() == data for p, data in files.items())
        approvals.append(request)
        return True

    def verify(mode):
        assert all((root / p).read_bytes() == data for p, data in files.items())
        assert len(approvals) == int(mode == "mac")
        result = ("touch · SSH · LLDB · input 40 · into · stack · threads · over · delta 2 · out · clear · continue · Total = 42 · exit 0"
                  if approvals else "no execution")
        print("ZED_DEBUG_OK", mode, "GPUI · keys · JSONC · F9 ·", result, flush=True)

    verify.debug_approval = approve
    return verify


if __name__ == "__main__":
    run("debug", ("list", "paused", "output", "stack"), fixture, capture_mode="mac")
