"""Fetch saved remote bytes into the simulated Documents container."""
import re
import struct
import sys
import time
from pathlib import Path

from test_preview_project import run


def fixture(root, local):
    files = {
        "guide.md": "# Café 📱\r\n".encode(),
        "Assets/image.bin": bytes(range(256)) * 350,
        "Assets/outils/build.sh": b"#!/bin/sh\nexit 0\n",
        "Assets/.env.example": b"LANG=fr\n",
        "version.txt": b"initial\n",
    }
    for path, content in files.items():
        dest = root / path
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_bytes(content)
    (root / "Assets/outils/build.sh").chmod(0o700)
    (root / "Assets/vide").mkdir()
    with (root / "archive.bin").open("xb") as large:
        large.truncate(16 * 1024 * 1024 + 1)
    (local / "Sources").mkdir()
    (local / "Original").mkdir()
    fresh = local.with_name("Copie-" + local.name.removeprefix("QA-"))
    assert not fresh.exists()
    initial = set(root.iterdir())
    before = set(local.iterdir())

    def change(event):
        if event == "external":
            files["version.txt"] = b"changed by test after selecting\n"
            (root / "version.txt").write_bytes(files["version.txt"])
        elif event == "replace":
            (local / "Original").rename(local / "Archive")
            (local / "Original").mkdir()

    def verify(mode):
        remote = mode != "local"
        detail = "GPUI · touch · palette · folder · cancel · conflict · stale source · stale destination · limit · new project" if remote else "hidden"
        marker = f"ZED_DOWNLOAD_OK {mode} · {detail}"
        log = Path(f"logs/preview-dl-{mode}.log")
        deadline = time.monotonic() + 3
        while marker not in log.read_text().splitlines() and time.monotonic() < deadline:
            time.sleep(.05)
        assert log.read_text().splitlines().count(marker) == 1
        if mode == "mac":
            match = re.search(
                r"^ZED_DOWNLOAD_LAYOUT mac · Size \{ (\d+)px × (\d+)px \} .*wide=(true|false)$",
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
        assert set(root.iterdir()) == initial
        for path, content in files.items():
            assert (root / path).read_bytes() == content
        assert (root / "archive.bin").stat().st_size == 16 * 1024 * 1024 + 1
        assert (root / "Assets/vide").is_dir()
        assert (root / "Assets/outils/build.sh").stat().st_mode & 0o100
        assert (local / "duo.txt").read_bytes() == b"local\n"
        if remote:
            assert set(local.iterdir()) == before | {local / "Archive"}
            assert not any((local / "Original").iterdir())
            assert not any((local / "Archive").iterdir())
            tree = local / "Sources"
            assert {p.relative_to(tree) for p in tree.rglob("*")} == {
                Path("Assets") / p.relative_to(root / "Assets")
                for p in [root / "Assets", *(root / "Assets").rglob("*")]
            }
            for path, content in files.items():
                if path.startswith("Assets/"):
                    assert (tree / path).read_bytes() == content
            assert (tree / "Assets/vide").is_dir()
            assert (tree / "Assets/outils/build.sh").stat().st_mode & 0o100
            assert list(fresh.iterdir()) == [fresh / "guide.md"]
            assert (fresh / "guide.md").read_bytes() == files["guide.md"]
            (fresh / "guide.md").unlink()
            fresh.rmdir()
        else:
            assert set(local.iterdir()) == before and not fresh.exists()
            assert not any((local / "Sources").iterdir())
        print(marker, flush=True)
        proof = "binary · executable · empty · UTF-8 · CRLF · originals · no residue" if remote else "unchanged"
        print(f"ZED_DOWNLOAD_DISK_OK {mode} · {proof}", flush=True)

    verify.change = change
    return verify


if __name__ == "__main__":
    run("dl", ("menu", "projects", "folder", "conflict", "new"), fixture, capture_mode="mac")
