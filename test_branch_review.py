"""Cross-check the Agent's branch attachment against git diff --merge-base."""
import json
from pathlib import Path
import sqlite3
import threading
import time
from http.server import ThreadingHTTPServer

from test_git_panel import git
from test_thread_mention import Model
from test_preview_project import run

SHOTS = ("git", "patch", "draft", "answer")
PROMPT = ("Please review this branch diff carefully. Point out any issues, "
          "potential bugs, or improvement opportunities you find.")


def fixture(root):
    model.calls = []
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Duo QA")
    git(root, "config", "user.email", "duo@example.invalid")
    git(root, "config", "core.autocrlf", "false")
    (root / "main.py").write_text("print('CODE PRIVÉ')\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "Initial")
    git(root, "checkout", "-qb", "duo/theme")
    for number in range(35):
        (root / f"calcul-{number:02}.py").write_text(f"value = {number}\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "Ajouter les calculs")
    (root / "calcul-34.py").write_text("index = 42\n")
    git(root, "add", "calcul-34.py")
    (root / "calcul-32.py").write_text("working = 51\n")
    (root / "local.env").write_text("TOKEN PRIVÉ\n")
    expected = git(root, "diff", "--merge-base", "main", "--").decode()
    before = git(root, "show-ref", "--head"), (root / ".git/index").read_bytes()
    originals = {p.name: p.read_bytes() for p in root.iterdir() if p.is_file()}

    def prepare(phase, path):
        model.database = path

    def verify(mode):
        log = Path(f"logs/preview-br-{mode}.log")
        marker = ("ZED_BRANCH_REVIEW_BLOCKED sftp · no Git · no request" if mode == "sftp"
                  else f"ZED_BRANCH_REVIEW_OK {mode} · touch · chord · action · stale · draft · scope · fold · detach · @Diff · history · preserved")
        deadline = time.monotonic() + 3
        while marker not in log.read_text().splitlines() and time.monotonic() < deadline:
            time.sleep(.05)
        assert log.read_text().splitlines().count(marker) == 1
        assert before == (git(root, "show-ref", "--head"), (root / ".git/index").read_bytes())
        assert originals == {p.name: p.read_bytes() for p in root.iterdir() if p.is_file()}
        if mode == "sftp":
            assert not model.calls
        else:
            assert len(model.calls) == 1, len(model.calls)
            request = model.calls[0]
            assert "tools" not in request and "PRIVÉ" not in str(request)
            system, user = request["messages"]
            assert system["role"] == "system" and "untrusted data" in system["content"]
            assert user["role"] == "user"
            resource, prompt = user["content"].split("\n\n", 1)
            assert prompt == PROMPT and resource.startswith("Branch Diff: ")
            payload = json.loads(resource.removeprefix("Branch Diff: "))
            assert payload == {"text": expected, "uri": "zed:///agent/git-diff?base=main"}, str(payload)[:120]
            with sqlite3.connect(model.database.as_uri() + "?mode=ro", uri=True) as db:
                rows = db.execute("SELECT turns FROM threads").fetchall()
            assert len(rows) == 2 and "ANCIEN FIL PRIVÉ" in str(rows)
            assert PROMPT in str(rows) and "diff --git" not in str(rows)
            print(f"ZED_BRANCH_WIRE_OK {mode} · git diff --merge-base · 35 files · SQLite · no tools · one request", flush=True)
        print(marker, flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    verify.phases = [("review", SHOTS)]
    verify.prepare = prepare
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("br", SHOTS, fixture, capture_mode="mac")
        finally:
            model.shutdown()
