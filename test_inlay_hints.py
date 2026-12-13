"""Replay inlay hints in a paired session and verify isolation on other profiles."""

from unittest.mock import patch

import paired_lsp
from test_preview_project import run

# Observe the real SSH subsystem without replacing the language servers.
requests = []
navigate = paired_lsp.navigate


async def observe(request, load_sources):
    result = await navigate(request, load_sources)
    if request["method"] == "inlayHint":
        requests.append((request["path"], request["offset"]))
    return result


def fixture(root):
    requests.clear()
    files = {
        "prix.ts": 'function total(prix: number, nb: number) {\n    return prix * nb;\n}\n\n"🍎"; let sum = total(2, 4);\n',
        "calcul.py": 'def total(prix: int, nb: int) -> int:\n    return prix * nb\n\n"🍎"; calc = total(2, 4)\n',
        "lib.rs": 'fn total(prix: i32, nb: i32) -> i32 {prix*nb}\nfn go(){\n    let _ = "🍎";\n    let sum = total(2, 4);\n}\n',
    }
    originals = {
        root / name: source.replace("\n", "\r\n").encode()
        for name, source in files.items()
    }
    for path, data in originals.items():
        path.write_bytes(data)

    def verify(mode):
        for path, data in originals.items():
            assert path.read_bytes() == data, path
        if mode == "mac":
            assert {name for name, _ in requests} == set(files), requests
            assert sum(name == "calcul.py" for name, _ in requests) >= 2, requests
        else:
            assert not requests, requests
        detail = (
            "UIKit · GPUI · vtsls display · size matrix · clipboard · basedpyright multicursor · rust-analyzer resolve · undo · refresh · stale · UTF16 · CRLF"
            if mode == "mac"
            else "unpaired · no request · CRLF"
        )
        print("ZED_INLAY_OK", mode, detail, flush=True)

    return verify


if __name__ == "__main__":
    with patch.object(paired_lsp, "navigate", observe):
        run("hint", ("ts", "py"), fixture, capture_mode="mac")
