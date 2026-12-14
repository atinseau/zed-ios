"""Verify the Git list, partial staging and navigation on a disposable repository."""
from pathlib import Path

from test_git_panel import git
from test_preview_project import run


def project(root):
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Duo QA")
    git(root, "config", "user.email", "duo@example.invalid")
    git(root, "config", "core.autocrlf", "false")
    files = ("settings.rs", "src/a.rs", "app/z.rs", "docs/note.md")
    for path in files[:3]:
        file = root / path
        file.parent.mkdir(exist_ok=True)
        file.write_text("const SIZE: usize = 1;\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "Initial")
    for path in files[:2]:
        (root / path).write_text("const SIZE: usize = 2;\n")
    git(root, "add", "--", *files[:2])
    (root / files[0]).write_text("const SIZE: usize = 3;\n")
    (root / files[2]).write_text("const SIZE: usize = 4;\n")
    (root / "docs").mkdir()
    (root / files[3]).write_text("# Café\n")
    head = git(root, "rev-parse", "HEAD")
    index = (root / ".git/index").read_bytes()
    contents = [(root / path).read_bytes() for path in files]

    def verify(mode):
        assert git(root, "rev-parse", "HEAD") == head
        assert (root / ".git/index").read_bytes() == index
        assert git(root, "show", ":settings.rs") == b"const SIZE: usize = 2;\n"
        assert contents == [(root / path).read_bytes() for path in files]
        if mode == "sftp":
            detail = "unsupported · files only"
        else:
            marker = f"ZED_GIT_LIST_UI_OK {mode} "
            log = Path(f"logs/preview-gl-{mode}.log").read_text()
            rows = [line for line in log.splitlines() if line.startswith(marker)]
            assert len(rows) == 1, rows
            print(rows[0], flush=True)
            detail = "partial index · HEAD · disk"
        print("ZED_GIT_LIST_OK", mode, detail, "· unchanged", flush=True)

    return verify


if __name__ == "__main__":
    run("gl", ("options", "status", "names", "tree"), project, capture_mode="mac")
