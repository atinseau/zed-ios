"""Verify the stash workflow against real Git in isolated local and SSH projects."""
from pathlib import Path
from test_git_panel import git
from test_preview_project import run


def project(root):
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Duo QA")
    git(root, "config", "user.email", "duo@example.invalid")
    git(root, "config", "core.autocrlf", "false")
    settings = root / "settings.rs"

    def write(size, delay):
        settings.write_text(f"const SIZE: usize = {size};\n"
                            + "".join(f"// repère {i}\n" for i in range(14))
                            + f"const DELAY: usize = {delay};\n")

    write(1, 30)
    git(root, "add", ".")
    git(root, "commit", "-qm", "Base")
    settings.write_text("sentinelle\n")
    git(root, "stash", "push", "-qm", "Témoin")
    write(2, 30)
    git(root, "add", "settings.rs")
    write(2, 40)
    (root / "notes.txt").write_text("notes du Duo\n")

    def snapshot():
        return (git(root, "symbolic-ref", "HEAD"), git(root, "show-ref", "--head"),
                git(root, "stash", "list", "--format=%H %gs"), git(root, "ls-files", "--stage"),
                git(root, "diff", "--cached", "--binary"), git(root, "diff", "--binary"),
                {p.relative_to(root): p.read_bytes() for p in root.rglob("*")
                 if ".git" not in p.relative_to(root).parts and p.is_file()})

    before = snapshot()
    assert len(before[2].splitlines()) == 1 and before[4] and before[5]

    def verify(mode):
        for label, expected, actual in zip(("HEAD", "refs", "stash", "index", "staged", "unstaged",
                                            "disk"), before, snapshot(), strict=True):
            assert actual == expected, (mode, label, expected, actual)
        if mode == "sftp":
            detail = "unsupported · files only · unchanged"
        else:
            marker = f"ZED_GIT_STASH_UI_OK {mode} "
            log = Path(f"logs/preview-gs-{mode}.log").read_text()
            rows = [line for line in log.splitlines() if line.startswith(marker)]
            assert rows == [marker + "· tabs · all tracked staged · index work extra · "
                            "apply pop drop · cancel · reload · partial"], rows
            print(rows[0], flush=True)
            detail = "HEAD · stash · partial index · disk · restored"
        print("ZED_GIT_STASH_OK", mode, detail, flush=True)

    return verify


if __name__ == "__main__":
    run("gs", ("create", "list", "detail", "patch", "drop", "apply"), project, capture_mode="mac")
