"""Restart the Duo twice without a live model, with the original project identity."""
import sqlite3
import threading
from http.server import ThreadingHTTPServer

from test_agent_diff_duo import Model, base
from test_preview_project import run


def fixture(root):
    model.calls = 0
    for name, value in base.items():
        (root / name).write_bytes(value.replace("\n", "\r\n").encode())
    (root / "owner.txt").write_text("autre onglet\n")
    database = None

    def rows():
        with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as db:
            return db.execute("SELECT review,search,turns FROM threads ORDER BY revision DESC").fetchall()

    def prepare(phase, path):
        nonlocal database
        database = path
        if phase != "seed":
            [(patch, search, turns)] = rows()
            assert model.calls == 2 and "gamma" in patch
            assert not any(token in patch for token in ("café", "bêta", "ancien"))
            assert "gamma" not in search and "gamma" not in turns
            # One file has changed outside the editor. The first restart must
            # not open either missing tab. Revert the fixture before retrying.
            (root / "notes.txt").write_bytes(
                b"externe\r\n" if phase == "stale" else "bêta\r\n".encode()
            )

    def verify(mode):
        assert model.calls == 3, model.calls
        saved = rows()
        assert len(saved) == 2 and all(not row[0] for row in saved)
        assert any("3/3" in row[2] for row in saved)
        for name, value in base.items():
            assert (root / name).read_bytes() == value.replace("\n", "\r\n").encode()
        assert (root / "owner.txt").read_text() == "autre onglet\n"
        print("ZED_DEFERRED_REVIEW_OK", mode, "GPUI · touch · history · two restarts · stale · closed files · selection · partial · dirty draft · profile · model · no resend · private · cancel · forget · SQLite · CRLF", flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    verify.phases = [("seed", ("menu", "saved")), ("stale", ("stale",)),
                     ("resume", ("history", "resume", "partial"))]
    verify.prepare = prepare
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("cp", ("menu", "saved", "stale", "history", "resume", "partial"), fixture, capture_mode="mac")
        finally:
            model.shutdown()
