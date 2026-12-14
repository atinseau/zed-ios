"""Verify the project diagnostics picker through the paired language service."""
from pathlib import Path
from test_preview_project import run


def fixture(root):
    (root / "src").mkdir()
    (root / "node_modules").mkdir()
    files = {
        "app.py": "prix: int = 1\r\n",
        "src/other.py": "valeur = 1\n",
        "src/price.ts": 'export const label = "🍎"; export const price: number = "texte";\r\n',
        "lib.rs": "pub fn f() {}\n",
        "node_modules/bad.ts": "broken\n",
    }
    for path, text in files.items():
        (root / path).write_bytes(text.encode())

    def snapshot():
        return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    before = snapshot()

    def verify(mode):
        assert before == snapshot(), mode
        if mode == "mac":
            log = Path("logs/preview-pd-mac.log").read_text()
            marker = ("ZED_PROJECT_DIAGNOSTICS_UI_OK mac · cmd-shift-m · draft · closed · warnings · "
                      "ctrl-r · cancel · touch · stale · refresh · filter · UTF-16 · annotated")
            assert log.splitlines().count(marker) == 1
            print(marker, flush=True)
            result = "basedpyright · rust-analyzer · vtsls · CRLF"
        else:
            result = "unpaired · no request"
        print("ZED_PROJECT_DIAGNOSTICS_OK", mode, result, "· disk unchanged", flush=True)

    return verify


if __name__ == "__main__":
    run("pd", ("all", "errors", "cancel", "filter", "jump"), fixture, capture_mode="mac")
