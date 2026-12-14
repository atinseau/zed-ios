"""Exercise the GPUI new thread menu and continuation at the 100-turn limit."""
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
import threading

from test_preview_project import run
from test_thread_mention import Model, PROMPT

SHOTS = ("menu", "source", "summary", "draft", "history")


def fixture(root):
    original = "private_content = 42\n"
    (root / "main.py").write_text(original)
    model.calls = []

    def prepare(phase, path):
        model.database = path

    def verify(mode):
        marker = f"ZED_NEW_THREAD_UI_OK {mode} · plus · cmd-alt-shift-n · escape · palette · GPUI · 100 turns · draft · history · cmd-n · private"
        assert Path(f"logs/preview-nt-{mode}.log").read_text().splitlines().count(marker) == 1
        assert len(model.calls) == 2, len(model.calls)
        generation, follow = model.calls
        assert all("tools" not in request for request in model.calls)
        assert "private_content" not in str(model.calls)
        original_turns = [[f"Étape {n} · migration", f"Résultat {n} · 🦀"] for n in range(1, 101)]
        messages = generation["messages"]
        assert messages[0]["role"] == "system" and messages[-1] == {"role": "user", "content": PROMPT}
        assert messages[1:-1] == [
            {"role": role, "content": content}
            for turn in original_turns for role, content in zip(("user", "assistant"), turn)
        ]
        question = "Quelle est la prochaine étape ?"
        assert len(follow["messages"]) == 2
        assert "thread summaries" in follow["messages"][0]["content"]
        assert follow["messages"][-1] == {"role": "user", "content":
            "Thread: Migration des données\n## migration\n- Résumé synthétique 🦀\n\n" + question}
        with sqlite3.connect(model.database.as_uri() + "?mode=ro", uri=True) as db:
            rows = db.execute("SELECT id,scope,title,revision,profile,turns FROM threads ORDER BY count DESC").fetchall()
        assert len(rows) == 2 and rows[0][0] != rows[1][0] and rows[0][1] == rows[1][1]
        assert [row[2] for row in rows] == ["Migration des données", question]
        assert all(row[3:5] == (1, "minimal") for row in rows)
        assert json.loads(rows[0][5]) == original_turns
        assert json.loads(rows[1][5]) == [[question, "Réponse de test"]]
        assert (root / "main.py").read_text() == original
        print(marker, flush=True)
        print("ZED_NEW_THREAD_OK", mode, "100 + 1 · original unchanged · minimal · no tools · two requests · SQLite", flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    verify.phases = [("resume", SHOTS)]
    verify.prepare = prepare
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("nt", SHOTS, fixture, capture_mode="mac")
        finally:
            model.shutdown()
