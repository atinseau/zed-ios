"""Compare Git panel navigation with Git CLI state in disposable workspaces."""
from pathlib import Path

from test_git_panel import git
from test_preview_project import run


def project(root, kind="gt", suite="TABS"):
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Duo QA")
    git(root, "config", "user.email", "duo@example.invalid")
    git(root, "config", "core.autocrlf", "false")
    file = root / "settings.rs"
    file.write_text("const SIZE: usize = 1;\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "Initial")
    git(root, "branch", "base")
    (root / "baseline.txt").write_text("baseline\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "Version stable")
    git(root, "checkout", "-qb", "feature")
    (root / "clock.rs").write_text("fn main() {}\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "Duo")
    file.write_text("const SIZE: usize = 2;\n")
    git(root, "add", "settings.rs")
    file.write_text("const SIZE: usize = 3;\n")
    for number in range(34):
        (root / f"note-{number:02}.txt").write_text(f"ligne {number}\n")
    refs = git(root, "show-ref", "--head")
    index = (root / ".git/index").read_bytes()
    contents = {p.name: p.read_bytes() for p in root.iterdir() if p.is_file()}

    def verify(mode):
        assert git(root, "symbolic-ref", "HEAD") == b"refs/heads/feature\n"
        assert git(root, "show-ref", "--head") == refs
        assert (root / ".git/index").read_bytes() == index
        assert git(root, "show", ":settings.rs") == b"const SIZE: usize = 2;\n"
        assert contents == {p.name: p.read_bytes() for p in root.iterdir() if p.is_file()}
        if mode == "sftp":
            detail = "unsupported · files only"
        else:
            marker = f"ZED_GIT_{suite}_UI_OK {mode} "
            log = Path(f"logs/preview-{kind}-{mode}.log").read_text()
            rows = [line for line in log.splitlines() if line.startswith(marker)]
            assert len(rows) == 1, rows
            print(rows[0], flush=True)
            detail = "feature · refs · index · disk"
        print(f"ZED_GIT_{suite}_OK", mode, detail, "· unchanged", flush=True)

    return verify


if __name__ == "__main__":
    run("gt", ("changes", "history", "file", "staged", "unstaged", "branch"), project, capture_mode="mac")
