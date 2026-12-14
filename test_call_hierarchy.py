"""Trace calls between project files through the real paired Zed language server."""
import time
from pathlib import Path
from unittest.mock import patch

import paired_lsp
from test_preview_project import run

SHOTS = ("incoming", "child", "outgoing", "split", "draft")
FILES = {
    "service.ts": """export function total(valeur: number) {
    return valeur + 1;
}
""",
    "client.ts": """import { total } from './service';
export function facture() {
    "🦀"; return total(10) + total(20);
}
function panier() {
    return facture();
}
""",
    "vue.ts": """import { total } from './service';
export function solde() {
    return total(9);
}
""",
    "test.py": """def double(valeur):
    return valeur * 2

def calcul():
    return double(3)
""",
    "lib.rs": """fn double(valeur: i32) -> i32 { valeur * 2 }
fn calcul() -> i32 { double(3) }
""",
}
requests = []
navigate = paired_lsp.navigate


async def observe(request, load_sources):
    result = await navigate(request, load_sources)
    if request["method"] in paired_lsp.CALL_METHODS:
        requests.append((request["method"], result["description"],
                         [(h["call"]["name"], h["call"]["count"]) for h in result["hits"]]))
    return result


def fixture(root):
    requests.clear()
    originals = {root / path: text.replace("\n", "\r\n").encode() for path, text in FILES.items()}
    for path, data in originals.items():
        path.write_bytes(data)

    def verify(mode):
        detail = ("GPUI · touch · palette · two sites · child · reverse · parent · filter · adjacent · draft · stale · UTF-8"
                  if mode == "mac" else "unpaired · no request")
        marker = f"ZED_CALLS_OK {mode} · {detail}"
        log = Path(f"logs/preview-ch-{mode}.log")
        deadline = time.monotonic() + 3
        while marker not in log.read_text().splitlines() and time.monotonic() < deadline:
            time.sleep(.05)
        assert log.read_text().splitlines().count(marker) == 1
        if mode == "mac":
            incoming = ("incomingCalls", "total", [("facture", 2), ("solde", 1)])
            child = ("incomingCalls", "facture", [("panier", 1)])
            outgoing = ("outgoingCalls", "facture", [("total", 2)])
            draft = ("outgoingCalls", "facture", [("total", 1)])
            assert requests == [incoming, child, outgoing, ("outgoingCalls", "total", []),
                                outgoing, child, incoming, draft, draft], requests
        else:
            assert not requests, requests
        for path, data in originals.items():
            assert path.read_bytes() == data, path
        print(marker, flush=True)
        print(f"ZED_CALLS_DISK_OK {mode} · 5 originals unchanged · {len(requests)} requests", flush=True)

    return verify


if __name__ == "__main__":
    with patch.object(paired_lsp, "navigate", observe):
        run("ch", SHOTS, fixture, capture_mode="mac")
