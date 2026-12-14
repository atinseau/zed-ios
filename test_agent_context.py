"""Inspect exact excerpts sent by the Duo Agent to a loopback provider."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import sqlite3
import threading

from test_preview_project import run


SHOTS = ("menu", "selection", "empty", "stale")


class Model(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers["Content-Length"])
        assert 0 < size <= 262144 and self.path == "/v1/chat/completions"
        request = json.loads(self.rfile.read(size))
        assert request["model"] == "duo-card-test"
        self.server.calls.append(request["messages"])
        message = {"role": "assistant", "content": "Réponse de test"}
        data = json.dumps({"choices": [{"message": message, "finish_reason": "stop"}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


def fixture(root):
    original = "import os\nrésultat = salut('🦀')  # privé\nsecret = 42\n"
    (root / "main.py").write_text(original)
    model.calls = []

    def prepare(phase, path):
        model.database = path

    def verify(mode):
        calls = model.calls
        assert len(calls) == 3, calls
        assert [len(m) for m in calls] == [2, 4, 2], calls
        assert [m[-1]["content"] for m in calls] == [
            "File main.py:L2:\nsalut('🦀')\n\nExplique cet appel.",
            "File main.py:L1:\nimport os\n\nEt cette ligne ?",
            "Sans contexte.",
        ], calls
        assert calls[1][1] == {"role": "user", "content": "Explique cet appel."}
        assert all(s not in str(calls) for s in ("résultat", "privé", "secret", "Bloqué", "autre contenu"))
        with sqlite3.connect(model.database.as_uri() + "?mode=ro", uri=True) as db:
            [(payload,)] = db.execute("SELECT turns FROM threads").fetchall()
        assert [q for q, _ in json.loads(payload)] == [
            "Explique cet appel.", "Et cette ligne ?", "Sans contexte."]
        assert "salut" not in payload and "import os" not in payload
        assert (root / "main.py").read_text() == original
        print("ZED_AGENT_CONTEXT_OK", mode, "selection · UTF-16 · cursor line · keys · palette · touch · draft · history · empty · stale · edit guard · SQLite · wire", flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    verify.phases = [("context", SHOTS)]
    verify.prepare = prepare
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("ct", SHOTS, fixture, capture_mode="mac")
        finally:
            model.shutdown()
