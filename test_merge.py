"""Verify edits and index contents with Git independently of the app."""
import subprocess

from test_preview_project import run


def fixture(root):
    def git(*args, expected=0):
        result = subprocess.run(
            ["git", *args], cwd=root, capture_output=True,
            env=dict(PATH="/usr/bin:/bin", HOME="/var/empty", GIT_CONFIG_NOSYSTEM="1", LC_ALL="C"),
        )
        assert result.returncode == expected, (args, result.stderr, result.stdout)
        return result.stdout

    git("init", "-q", "-b", "main")
    git("config", "user.name", "Duo QA")
    git("config", "user.email", "duo@example.invalid")
    git("config", "core.autocrlf", "false")
    git("config", "merge.conflictStyle", "diff3")
    file = root / "fusion.txt"
    part = root / "partiel.txt"
    middle = "".join(f"ligne {i}\n" for i in range(1, 11))

    def commit(side):
        file.write_text(f"Été 🍎\n{side} 1\n{middle}{side} 2\nfin\n")
        git("add", "fusion.txt")
        git("commit", "-qm", side)

    if (root / "duo.txt").exists():
        git("add", "duo.txt")
    part.write_bytes(b"initial\n")
    git("add", "partiel.txt")
    commit("base")
    git("checkout", "-qb", "incoming")
    commit("entrant")
    git("checkout", "-q", "main")
    commit("actuel")
    git("merge", "--no-edit", "incoming", expected=1)
    assert file.read_text().count("<<<<<<< ") == 2
    file.write_bytes(file.read_text().replace("\n", "\r\n").encode())
    part.write_bytes(b"index\n")
    git("add", "partiel.txt")
    part.write_bytes(b"index\nworktree\n")
    parents = git("rev-parse", "HEAD", "MERGE_HEAD").splitlines()
    unmerged = git("ls-files", "-u")
    assert len(unmerged.splitlines()) == 3
    expected = f"Été 🍎\nactuel 1\nentrant 1\n{middle}entrant 2\nfin\n".replace("\n", "\r\n").encode()

    def verify(mode):
        assert file.read_bytes() == expected
        assert git("show", ":partiel.txt") == b"index\n"
        assert part.read_bytes() == b"index\nworktree\n"
        if mode == "sftp":
            assert git("rev-parse", "HEAD", "MERGE_HEAD").splitlines() == parents
            assert git("ls-files", "-u") == unmerged
            result = "SFTP only · index unchanged"
        else:
            assert git("show", "HEAD:fusion.txt") == expected
            assert git("show", "HEAD:partiel.txt") == b"index\n"
            assert git("show", "-s", "--format=%P", "HEAD").split() == parents
            assert not git("ls-files", "-u")
            for name in ("MERGE_HEAD", "AUTO_MERGE", "MERGE_MODE", "MERGE_MSG"):
                assert not (root / ".git" / name).exists(), name
            assert git("diff", "--name-only").splitlines() == [b"partiel.txt"]
            result = "index · parents · partial"
        print("ZED_MERGE_OK", mode,
              "GPUI · touch · keys · diff3 · both · base · undo · save · CRLF ·", result, flush=True)

    return verify


if __name__ == "__main__":
    run("merge", ("panel", "review", "ready"), fixture, capture_mode="mac")
