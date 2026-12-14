"""Exercise quick open, tab batches and split directions with a disappearing result."""
import re
import struct
import sys
import time
from pathlib import Path

from test_preview_project import run


def fixture(root):
    for path, content in {
        "guide.md": "# Original\n",
        "team/alpha.txt": "Alpha\n",
        "team/beta.txt": "export {}\n🦀 café\nconst name = 'Duo'\n",
        "team/gamma.txt": "Gamma\n",
        "team/generated/hidden.txt": "Excluded\n",
        "docs/plan.md": "# Plan\n",
        "unused.txt": "Inactive\n",
        "gone.txt": "Remove after indexing\n",
        ".ignore": "team/generated/\n",
    }.items():
        (root / path).parent.mkdir(exist_ok=True, parents=True)
        (root / path).write_bytes(content.encode())

    def snapshot():
        return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}

    before = snapshot()

    def remove():
        file = Path("gone.txt")
        assert (root / file).read_bytes() == before.pop(file)
        (root / file).unlink()

    def verify(mode):
        detail = "UIKit · GPUI · touch · cycle · stay · UTF-16 · ignored · multi · draft · cancel · stale · missing · four splits · release"
        marker = f"ZED_FINDER_OK {mode} · {detail}"
        log = Path(f"logs/preview-ff-{mode}.log")
        deadline = time.monotonic() + 3
        while marker not in log.read_text().splitlines() and time.monotonic() < deadline:
            time.sleep(.05)
        assert log.read_text().splitlines().count(marker) == 1
        pairs = [line for line in log.read_text().splitlines()
                 if line.startswith(f"ZED_ENTRY_PAIR_OK {mode} finder · ")]
        assert len(pairs) == 1, pairs
        print(pairs[0], flush=True)
        if mode == "mac":
            match = re.search(
                r"^ZED_FINDER_LAYOUT mac · Size \{ (\d+)px × (\d+)px \} .*wide=(true|false)$",
                log.read_text(), re.MULTILINE,
            )
            assert match
            width, height = map(int, match.groups()[:2])
            assert (match[3] == "true") == ((width, height) in {(669, 951), (951, 669)})
            assert len(sys.argv[2:]) == 5
            for shot in sys.argv[2:]:
                with open(shot, "rb") as png:
                    header = png.read(24)
                assert header.startswith(b"\x89PNG\r\n\x1a\n")
                assert struct.unpack(">II", header[16:]) == (width * 3, height * 3), shot
        assert Path("gone.txt") not in before and snapshot() == before, mode
        print(marker, flush=True)
        print(f"ZED_FINDER_DISK_OK {mode} · external deletion only · drafts unchanged on disk", flush=True)

    verify.remove = remove
    return verify


if __name__ == "__main__":
    run("ff", ("menu", "stay", "multi", "missing", "split"), fixture, capture_mode="mac")
