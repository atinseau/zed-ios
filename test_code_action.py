"""Replay code actions in a paired session and verify isolation on other profiles."""

from unittest.mock import patch

import paired_lsp
from test_preview_project import run

# Observe the real SSH subsystem without replacing the language servers.
requests = []
navigate = paired_lsp.navigate


async def observe(request, load_sources):
    result = await navigate(request, load_sources)
    if request["method"] == "codeAction":
        requests.append((request["path"], request["offset"]))
    return result


def fixture(root):
    requests.clear()
    files = {
        "prix.ts": 'const amount = 5;\n"🍎"; console.log(amunt);\n',
        "calcul.py": 'import os\nprint("test")\n',
        "lib.rs": "pub fn main() {let mut sum = 2;}\n",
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
            offsets = [offset for name, offset in requests if name == "prix.ts"]
            assert len(offsets) >= 3, offsets
        else:
            assert not requests, requests
        detail = (
            "UIKit · GPUI · vtsls · basedpyright · rust-analyzer · touch · undo · redo · stale · UTF16 · CRLF"
            if mode == "mac"
            else "unpaired · no request · CRLF"
        )
        print("ZED_CODE_ACTION_OK", mode, detail, flush=True)

    return verify


if __name__ == "__main__":
    with patch.object(paired_lsp, "navigate", observe):
        run("fix", ("menu", "result"), fixture, capture_mode="mac")
