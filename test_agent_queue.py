"""Exercise the GPUI follow-up queue against a gated loopback provider."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import sqlite3
import threading
import time

from test_preview_project import run


SHOTS = ("compose", "queue", "delivered", "paused", "expanded", "draft")
SECOND = "Comment vérifier la correction ?"
FIRST = "Quels fichiers faut-il corriger ?"
GATES = {"Plan", "Stop", "Lent", "Interruption", "Contexte", "Panne", "Inspection", "Revue", "Privé"}


class Model(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers["Content-Length"])
        assert 0 < size <= 262144 and self.path == "/v1/chat/completions"
        request = json.loads(self.rfile.read(size))
        assert request["model"] == "duo-card-test"
        messages = request["messages"]
        tag = messages[-1]["content"].rsplit("\n", 1)[-1]
        db = self.server.database
        calls = self.server.calls
        calls.append((tag, messages))
        if tag in GATES or tag == SECOND:
            token = db.stem.removeprefix("qa-threads-")
            name = "second" if tag == SECOND else tag
            path = db.parent / f"qa-mq-gate-{name}-{token}.ok"
            path.touch(exist_ok=False)
            deadline = time.monotonic() + 40
            while path.exists():
                if time.monotonic() >= deadline:
                    return
                time.sleep(.025)
        if tag == "Réessai" and sum(key == tag for key, _ in calls) == 1:
            self.send_error(503)
            return
        finish = "stop"
        text = {
            "Plan": "Il faut d’abord vérifier le démarrage du service.",
            FIRST: "Le changement concerne main.py.",
            SECOND: "Relance les tests du service.",
            "Corrige": "```python\nbrouillon = 3\n```",
        }.get(tag, "Réponse · " + tag)
        content = {"role": "assistant", "content": text}
        if tag == "Inspection":
            content = {"role": "assistant", "content": None, "tool_calls": [
                {"id": "tool-1", "type": "function", "function": {
                    "name": "read_file", "arguments": json.dumps({"path": "local.py"})}}]}
            finish = "tool_calls"
        data = json.dumps({"choices": [{"message": content, "finish_reason": finish}]}).encode()
        try:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            assert tag in ("Stop", "Lent", "Interruption")

    def log_message(self, *_):
        pass


def fixture(root):
    (root / "main.py").write_text("service = 1\n")
    (root / "local.py").write_text("confidentiel = 1\n")
    model.calls = []

    def prepare(phase, path):
        model.database = path

    def verify(mode):
        calls = model.calls
        tags = [key for key, _ in calls]
        assert tags == [
            "Plan", FIRST, SECOND, "Stop", "Lent", "Priorité", "Dernière",
            "Interruption", "Immédiat", "Contexte", "Relis le fichier.", "Panne",
            "Réessai", "Réessai", "Inspection", "Sans ce fichier", "Revue", "Corrige",
            "Après revue", "Propose un test.", "Fin du bloc", "Privé", "En mémoire"
        ], tags
        assert all(s not in str(calls) for s in (
            "ne_pas_envoyer", "Retirer", "Vider", "Première question", "confidentiel"))
        prompt = "Explique ce code 🦀\n    def état():\n        return 42\nPropose un test."
        long = "    valeur = 'é'\n" * 300 + "\nFin du bloc"
        for index, text in [(8, "Priorité\nImmédiat"), (19, prompt), (20, long),
                            (22, "Suite privée\nEn mémoire")]:
            assert calls[index][1][-1]["content"].endswith("\n\n" + text)
        assert calls[20][1][-3] == {"role": "user", "content": prompt}
        assert calls[1][1][-2]["content"].startswith("Il faut")
        assert calls[2][1][-2]["content"].startswith("Le changement")
        assert calls[2][1][-1]["content"].startswith("File main.py:\nservice = 1")
        assert "brouillon = 2" in calls[10][1][-1]["content"]
        assert calls[12][1] == calls[13][1]
        steer = calls[15][1]
        assert steer[-2]["role"] == "tool" and steer[-2]["content"].startswith("Permission denied")
        assert steer[-1] == {"role": "user", "content": "Sans ce fichier"}
        assert (root / "main.py").read_text() == "service = 1\n"
        with sqlite3.connect(model.database.as_uri() + "?mode=ro", uri=True) as db:
            [(payload,)] = db.execute("SELECT turns FROM threads").fetchall()
        assert "Privé" not in payload and "En mémoire" not in payload
        saved = [q for q, _ in json.loads(payload)]
        assert saved == ["Plan", FIRST, SECOND, "Priorité", "Dernière", "Priorité\nImmédiat", "Contexte",
                         "Relis le fichier.", "Panne", "Réessai", "Inspection\n\nSans ce fichier",
                         "Revue", "Corrige", "Après revue", prompt, long], saved
        assert "ne_pas_envoyer" not in payload
        print("ZED_COMPOSER_OK", mode, "UIKit · Return · GPUI · touch · keys · expand · collapse · paste · indent · draft · private · queue · interrupt · 32 KiB guard · SQLite · wire", flush=True)
        print("ZED_AGENT_QUEUE_OK", mode, "touch · keys · palette · FIFO · edit · clear · remove · stop · priority · interrupt · steer · refusal · stale · retry · review · other tab · SQLite · guard close · private · 23 requests · 16 saved turns", flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    verify.phases = [("queue", SHOTS)]
    verify.prepare = prepare
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("mq", SHOTS, fixture, capture_mode="mac")
        finally:
            model.shutdown()
