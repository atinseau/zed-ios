"""Verify navigation with live libgit2, paired diagnostics and a plain SFTP control."""
import os
import re
import struct
import subprocess
import sys
import time
from pathlib import Path

from test_preview_project import run


def fixture(root):
    def git(*args):
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        return subprocess.check_output(
            ["git", "-c", "user.name=Duo QA", "-c", "user.email=qa@localhost",
             "-c", "core.hooksPath=/dev/null", *args], cwd=root, env=env,
        )

    git("init", "-q")
    for path, content in {
        "a.md": "# Site\n",
        "app.py": "prix: int = 1\n",
        "assets/index.css": "a {}\n",
        "lib/unused.py": "import os\n",
        "src/work.css": "body {}\n",
        "src/removed.css": "a {}\n",
        "z.md": "# Notes\n",
    }.items():
        (root / path).parent.mkdir(exist_ok=True)
        (root / path).write_text(content)
    git("add", ".")
    git("commit", "-qm", "start")
    (root / "assets/index.css").write_text("a { color: red }\n")
    (root / "src/work.css").write_text("body { color: blue }\n")
    (root / "added.md").write_text("added\n")
    git("add", ".")
    (root / "src/work.css").write_text("body { color: green }\n")
    (root / "src/removed.css").unlink()
    (root / "free.md").write_text("untracked\n")
    (root / "z.md").write_text("# Fin\n")

    def snapshot():
        return (git("rev-parse", "HEAD"), git("ls-files", "-s"), git("status", "--porcelain"),
                {p.relative_to(root): p.read_bytes() for p in root.rglob("*")
                 if ".git" not in p.parts and p.is_file()})

    before = snapshot()
    assert b"M  assets/index.css" in before[2] and b"MM src/work.css" in before[2]
    assert b" M z.md" in before[2] and b" D src/removed.css" in before[2]

    def verify(mode):
        detail = "GPUI · touch · Vim · palette · index · working · boundary · tabs"
        if mode == "mac":
            detail += " · draft · closed · severity"
        if mode == "sftp":
            detail = "hidden"
        marker = f"ZED_TREE_NAV_OK {mode} · {detail}"
        log = Path(f"logs/preview-tn-{mode}.log")
        deadline = time.monotonic() + 3
        while marker not in log.read_text().splitlines() and time.monotonic() < deadline:
            time.sleep(.05)
        assert log.read_text().splitlines().count(marker) == 1
        if mode == "mac":
            match = re.search(
                r"^ZED_TREE_NAV_LAYOUT mac · Size \{ (\d+)px × (\d+)px \} .*wide=(true|false)$",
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
        assert snapshot() == before, mode
        print(marker, flush=True)
        print(f"ZED_TREE_NAV_DISK_OK {mode} · HEAD · index · files", flush=True)

    return verify


if __name__ == "__main__":
    run("tn", ("menu", "index", "working", "error", "warning"), fixture, capture_mode="mac")
