"""Exercise native formatting on disposable Duo projects."""

from unittest.mock import patch

import paired_lsp
from test_preview_project import run

requests = []
navigate = paired_lsp.navigate


async def observe(request, load_sources):
    if request["method"] in ("formatting", "rangeFormatting"):
        requests.append((request["path"], request["method"]))
    return await navigate(request, load_sources)


def fixture(root):
    requests.clear()
    files = {
        "prix.ts": 'const article="🍎";\nlet prix=2;\nlet quantite=3;\nlet total=prix*quantite;\n',
        "calcul.py": "x=2\ny=4\n",
        "main.rs": "fn main(){let x=2;}\n",
        "test.py": "p=3\n",
    }
    for name, text in files.items():
        (root / name).write_bytes(text.replace("\n", "\r\n").encode())

    def verify(mode):
        if mode == "mac":
            assert ("prix.ts", "rangeFormatting") in requests, requests
            assert ("main.rs", "formatting") in requests, requests
            assert requests.count(("calcul.py", "formatting")) == 2, requests
            assert ("test.py", "formatting") not in requests, requests
            files["calcul.py"] = "x = 5\ny = 6\n"
            files["test.py"] = "p=8\n"
        else:
            assert not requests, requests
        for name, text in files.items():
            assert (root / name).read_bytes() == text.replace("\n", "\r\n").encode(), (
                mode,
                name,
                (root / name).read_bytes(),
            )
        print(
            "ZED_FORMAT_OK",
            mode,
            "UIKit · GPUI · TypeScript · multisélection · undo · stale · rustfmt · Ruff · save · bypass · save all · CRLF"
            if mode == "mac"
            else "unpaired · no request · CRLF",
            flush=True,
        )

    return verify


if __name__ == "__main__":
    with patch.object(paired_lsp, "navigate", observe):
        run("format", ("before", "after"), fixture, capture_mode="mac")
