"""Real kernel, disposable project, and a fixed allow-list for synthetic test cells."""
from pathlib import Path
from test_preview_project import run

SELECTION = "prefix = 'été'\nprint(prefix)"
VALUE = "# %%\nv = 40"
ADD = "# %%\nv + 2"
SLEEP = "# %%\nimport time\ntime.sleep(60)"
READ = "# %%\nv"
DRAFT = "# %%\nimport time\ntime.sleep(1)\nprint('ancien')"
PNG = "# %%\nfrom IPython.display import Image\nImage(filename='logo.png')"
SOURCE = "\r\n".join([s.replace("\n", "\r\n") for s in
                      [SELECTION, VALUE, ADD, SLEEP, READ, DRAFT, PNG]]) + "\r\n"


def fixture(root):
    path = root / "notes.py"
    path.write_bytes(SOURCE.encode())
    icon = Path(__file__).parent / "build/Zed.app/AppIcon60x60@2x.png"
    (root / "logo.png").write_bytes(icon.read_bytes())
    expected = [SELECTION, VALUE, ADD, SLEEP, READ, PNG, DRAFT, READ]
    calls = []

    async def approve(request):
        assert request["path"] == "notes.py" and request["cwd"] == str(root)
        assert request["cells"] == [expected[len(calls)]], request
        assert request["existing_session"] == (0 < len(calls) < 7)
        calls.append(request["cells"][0])
        return True

    def verify(mode):
        assert calls == (expected if mode == "mac" else []), calls
        assert path.read_bytes() == SOURCE.encode()
        result = ("SSH · Jupyter · touch · selection · advance · in place · 42 · inline · interrupt · resume · PNG · stale · clear · restart · NameError · stop"
                  if mode == "mac" else "unpaired · no execution")
        print("ZED_REPL_OK", mode, "GPUI · keys · Python · CRLF ·", result, flush=True)

    verify.repl_approval = approve
    return verify


if __name__ == "__main__":
    run("repl", ("result", "inline", "interrupt", "image", "png", "restart"), fixture, capture_mode="mac")
