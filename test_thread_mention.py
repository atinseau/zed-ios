"""Validate user-approved Agent thread summaries with a local model fixture."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
import threading

from test_preview_project import run

SHOTS = ("list", "source", "summary", "attached", "archive")
PROMPT = Path("zed/crates/agent_settings/src/prompts/summarize_thread_detailed_prompt.txt").read_text()


class Model(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers["Content-Length"])
        assert 0 < size <= 262144 and self.path == "/v1/chat/completions"
        request = json.loads(self.rfile.read(size))
        assert request["model"] == "duo-card-test"
        self.server.calls.append(request)
        messages = request["messages"]
        if messages[-1]["content"] == PROMPT:
            title = messages[1]["content"].split(" · ")[1]
            response = f"## {title}\n- Résumé synthétique 🦀"
        else:
            response = "Réponse de test"
        answer = {"role": "assistant", "content": response}
        data = json.dumps({"choices": [{"message": answer, "finish_reason": "stop"}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


def fixture(root):
    original = "private_content = 42\n"
    (root / "main.py").write_text(original)
    model.calls = []

    def prepare(phase, path):
        model.database = path

    def verify(mode):
        marker = f"ZED_THREAD_MENTION_UI_OK {mode} · touch · search · archives · preview · draft · detach · edit guard"
        assert Path(f"logs/preview-mt-{mode}.log").read_text().splitlines().count(marker) == 1
        calls = model.calls
        assert len(calls) == 5, calls
        assert all(secret not in str(calls) for secret in (
            "private_content", "CORRECTIF PRIVÉ", "OUTIL PRIVÉ", "Cache du projet", "src/store.rs"))
        for index, title in [(0, "Migration SQLite"), (1, "Ancien format"), (3, "Ancien format")]:
            request = calls[index]
            assert "tools" not in request
            messages = request["messages"]
            assert "Summarize" in messages[0]["content"] and messages[0]["role"] == "system"
            expected = []
            for n in range(1, 7):
                expected.append({"role": "user", "content": f"Question {n} · {title}"})
                expected.append({"role": "assistant", "content": f"Réponse {n} · 🦀"})
            expected.append({"role": "user", "content": PROMPT})
            assert messages[1:] == expected
        comparison = calls[2]["messages"]
        assert len(comparison) == 2 and "thread summaries" in comparison[0]["content"]
        assert comparison[-1]["content"] == (
            "Thread: Migration SQLite\n## Migration SQLite\n- Résumé synthétique 🦀\n\n"
            "Thread: Ancien format\n## Ancien format\n- Résumé synthétique 🦀\n\nCompare ces choix.")
        assert [m["content"] for m in calls[4]["messages"][1:]] == [
            "Compare ces choix.", "Réponse de test", "Sans pièce jointe."]
        with sqlite3.connect(model.database.as_uri() + "?mode=ro", uri=True) as db:
            rows = db.execute("SELECT title, turns FROM threads").fetchall()
        assert len(rows) == 4 and "synthétique" not in str(rows)
        assert [q for q, _ in json.loads(dict(rows)["Compare ces choix."])] == [
            "Compare ces choix.", "Sans pièce jointe."]
        assert (root / "main.py").read_text() == original
        print(marker, flush=True)
        print("ZED_THREAD_MENTION_OK", mode, "desktop prompt · full history · no tools · two summaries · SQLite · wire", flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    verify.phases = [("summary", SHOTS)]
    verify.prepare = prepare
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("mt", SHOTS, fixture, capture_mode="mac")
        finally:
            model.shutdown()
