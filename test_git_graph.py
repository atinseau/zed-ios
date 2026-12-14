"""Cross-check Zed's selected SHA with Git, including lightweight and annotated tags."""
from pathlib import Path
from test_git_panel import git
from test_preview_project import run


def project(root):
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Duo QA")
    git(root, "config", "user.email", "duo@example.invalid")
    git(root, "config", "core.autocrlf", "false")
    (root / "settings.rs").write_text("const SIZE: usize = 1;\n")
    for path in ("app/ui/clock.rs", "app/model.rs", "tests/clock.rs", "docs/guide.md"):
        target = root / path
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_text(path + "\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "Fondations")
    first = git(root, "rev-parse", "HEAD").decode().strip()
    git(root, "tag", "alpha")
    git(root, "tag", "-a", "release/1.0", "-m", "Version initiale")
    for i in range(1, 30):
        (root / "app/model.rs").write_text(f"const TICKS: usize = {i};\n")
        git(root, "commit", "-qam", f"Horloge · étape {i:02}")
    git(root, "tag", "v2.0")
    assert git(root, "rev-parse", "release/1.0^{}").decode().strip() == first
    assert git(root, "rev-parse", "HEAD~29").decode().strip() == first
    settings = root / "settings.rs"
    settings.write_text("const SIZE: usize = 2;\n")
    git(root, "add", "settings.rs")
    settings.write_text("const SIZE: usize = 3;\n")
    refs = git(root, "show-ref", "--head")
    index = (root / ".git/index").read_bytes()

    def files():
        return {p.relative_to(root): p.read_bytes() for p in root.rglob("*")
                if ".git" not in p.relative_to(root).parts and p.is_file()}

    before = files()

    def verify(mode):
        assert git(root, "symbolic-ref", "HEAD") == b"refs/heads/main\n"
        assert git(root, "show-ref", "--head") == refs
        assert (root / ".git/index").read_bytes() == index
        assert files() == before
        if mode == "sftp":
            detail = "unsupported · files only"
        else:
            marker = f"ZED_GIT_GRAPH_UI_OK {mode} "
            log = Path(f"logs/preview-gh-{mode}.log").read_text()
            rows = [line for line in log.splitlines() if line.startswith(marker)]
            assert len(rows) == 1 and rows[0].endswith(" · " + first), rows
            print(rows[0], flush=True)
            detail = "HEAD~29 · peeled tag · refs · index · disk"
        print("ZED_GIT_GRAPH_OK", mode, detail, "· unchanged", flush=True)

    return verify


if __name__ == "__main__":
    run("gh", ("history", "flat", "tree", "tags", "anchor"), project, capture_mode="mac")
