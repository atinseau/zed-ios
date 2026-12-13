"""Replay signature help in a paired session and verify isolation on other profiles."""

from unittest.mock import patch

import paired_lsp
from test_preview_project import run

# Observe the real SSH subsystem without replacing the language servers.
requests = []
navigate = paired_lsp.navigate


async def observe(request, load_sources):
    result = await navigate(request, load_sources)
    if request["method"] == "signatureHelp":
        requests.append((request["path"], request["offset"]))
    return result


def fixture(root):
    requests.clear()
    files = {
        "prix.ts": """export function total(prix: number, nb: number): number;
export function total(prix: string, nb: number): string;
export function total(prix: any, nb: number) {
    return prix * nb;
}

"🍎"; total(2, 4);
""",
        "calcul.py": '''def total(prix: int, count: int) -> int:
    """Calcule le montant du panier."""
    return prix * count

"🍎"; total(2, 4)
''',
        "montant.js": """function total(prix, nb) {
    return prix * nb;
}

"🍎"; total(2, 4);
""",
        "lib.rs": """fn total(prix: i32, nb: i32) -> i32 {
    prix * nb
}
fn achat() {
    let _ = "🍎"; total(2, 4);
}
""",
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
            # The stale request really reached the server and produced a reply.
            assert len(offsets) >= 4 and offsets[-1] == offsets[-2], offsets
        else:
            assert not requests, requests
        detail = (
            "UIKit · GPUI · vtsls TS/JS · basedpyright draft · rust-analyzer · touch · overloads · auto · stale · UTF16 · CRLF"
            if mode == "mac"
            else "unpaired · no signature · CRLF"
        )
        print("ZED_SIGNATURE_OK", mode, detail, flush=True)

    return verify


if __name__ == "__main__":
    with patch.object(paired_lsp, "navigate", observe):
        run("signature", ("ts", "py"), fixture, capture_mode="mac")
