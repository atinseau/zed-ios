"""Persist one approved tool result across two process restarts without resending."""
from http.server import ThreadingHTTPServer
import json
import sqlite3
import threading

from test_preview_project import run
from test_tool_cards import Model, fixture as tool_fixture


def fixture(root):
    check_requests = tool_fixture(root, model, report=False)
    database = None
    original = None

    def snapshot():
        with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as db:
            [(payload, search, turns, review)] = db.execute(
                "SELECT saved_tools,search,turns,review FROM threads"
            ).fetchall()
        assert len(model.calls) == 6 and len(json.loads(turns)) == 3
        assert all(text not in search + turns + review for text in
                   ("nébuleuse", "invisible17", "solstice21", "read_file", "local.py"))
        return json.loads(payload), turns

    def prepare(phase, path):
        nonlocal database, original
        database = path
        if phase == "seed":
            return
        cards, turns = snapshot()
        if phase == "resume":
            [card] = cards
            original = turns
            assert card["shared"] == model.calls[2]["messages"][-1]["content"]
            assert card["tool"] == "read_file" and card["turn"] == 1 and card["slot"] == 0
            assert "open" not in card and "nébuleuse" in card["shared"]
            assert all(s not in str(cards) for s in ("invisible17", "solstice21", "local.py"))
        else:
            assert not cards and turns == original

    def verify(mode):
        check_requests(mode)
        assert snapshot() == ([], original)
        print("ZED_SAVED_TOOLS_OK", mode, "touch · one approved snapshot · two restarts · scope · search · cancel · remove · SQLite · JSON · no resend", flush=True)

    verify.endpoint = check_requests.endpoint
    verify.phases = [("seed", ("keep", "kept")), ("resume", ("restored", "confirm")),
                     ("cleared", ("cleared",))]
    verify.prepare = prepare
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("ph", ("keep", "kept", "restored", "confirm", "cleared"), fixture, capture_mode="mac")
        finally:
            model.shutdown()
