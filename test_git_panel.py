"""Cross-check Duo Git navigation against a disposable project on disk."""
import subprocess

from test_preview_project import run


def git(root, *args, expected=0):
    result = subprocess.run(
        ["git", *args], cwd=root, capture_output=True,
        env=dict(PATH="/usr/bin:/bin", HOME="/var/empty", GIT_CONFIG_NOSYSTEM="1", LC_ALL="C"),
    )
    assert result.returncode == expected, (args, result.stderr)
    return result.stdout


def initialize(root):
    file = root / "settings.rs"
    file.write_text("const LIMIT: usize = 20;\n")

    def verify(mode):
        assert file.read_text() == "const LIMIT: usize = 20;\n"
        if mode == "sftp":
            assert not (root / ".git").exists()
            detail = "unsupported · files only"
        else:
            assert git(root, "symbolic-ref", "HEAD") == b"refs/heads/main\n"
            assert git(root, "ls-files") == b""
            assert b"?? settings.rs" in git(root, "status", "--porcelain")
            detail = "GPUI · touch · main · empty index"
        print("ZED_GIT_INIT_OK", mode, detail, flush=True)

    return verify


def project(root):
    file = root / "settings.rs"
    theme = root / "theme.txt"
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Duo QA")
    git(root, "config", "user.email", "duo@example.invalid")
    git(root, "config", "core.autocrlf", "false")
    theme.write_bytes(b"theme\r\n")
    file.write_text("const LIMIT: usize = 10;\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "Initial")
    file.write_text("const LIMIT: usize = 20;\n")
    git(root, "commit", "-qam", "Relever le seuil")
    file.write_text("const LIMIT: usize = 30;\n")
    git(root, "add", "settings.rs")
    file.write_text("const LIMIT: usize = 42;\n")
    theme.write_bytes("café 🦀\r\n".encode())
    (root / "new.txt").write_text("untracked")
    head = git(root, "rev-parse", "HEAD")
    index = (root / ".git/index").read_bytes()
    contents = {p.name: p.read_bytes() for p in root.iterdir() if p.is_file()}

    def verify(mode):
        assert git(root, "rev-parse", "HEAD") == head
        assert (root / ".git/index").read_bytes() == index
        assert git(root, "show", ":settings.rs") == b"const LIMIT: usize = 30;\n"
        assert contents == {p.name: p.read_bytes() for p in root.iterdir() if p.is_file()}
        detail = "unsupported · files only" if mode == "sftp" else (
            "GPUI · touch · empty workspace · modified tabs · CRLF · "
            "ViewFile · OpenFileAtHead · draft preserved")
        print("ZED_GIT_PANEL_OK", mode, detail, "· index and disk unchanged", flush=True)

    return verify


if __name__ == "__main__":
    run("gi", (), initialize)
    run("gp", ("options", "diff", "history", "editor"), project, capture_mode="mac")
