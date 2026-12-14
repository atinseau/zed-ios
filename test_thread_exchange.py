"""Pass actual desktop frames through GPUI, restart and continue over loopback."""
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import sqlite3
import threading

from test_preview_project import run


class Model(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers["Content-Length"])
        assert 0 < size <= 262144 and self.path == "/v1/chat/completions"
        request = json.loads(self.rfile.read(size))
        self.server.calls.append(request)
        payload = json.dumps({"choices": [{"message": {
            "role": "assistant", "content": "Suite validée."}, "finish_reason": "stop"}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *_):
        pass


SHOTS = ("options", "preview", "imported", "resume")
EXPECTED = [["Corrige le minuteur.", "Voici le changement."],
            ["Et les tests ?", "Deux tests\nréussis."]]


def fixture(root):
    (root / "main.py").write_text("service = 1\n")
    model.calls = []
    wire = Path(os.environ["ZED_DUO_EXCHANGE_DIR"])

    def rows():
        with sqlite3.connect(model.db) as db:
            return db.execute(
                "SELECT id, title, turns, profile, review, saved_tools FROM threads ORDER BY count"
            ).fetchall()

    def prepare(phase, path):
        model.db = path
        key = path.stem.removeprefix("qa-threads-")
        if phase == "import":
            frame = (wire / "desktop.zst").read_bytes()
            (path.parent / f"qa-tx-input-{key}.ok").write_bytes(base64.b64encode(frame))
        else:
            assert not model.calls
            original, imported = rows()
            assert json.loads(original[2]) == [["Fil initial", "À conserver"]]
            assert imported[0] != original[0] and imported[1] == "🔗 Minuteur · café 🦀"
            assert json.loads(imported[2]) == EXPECTED and imported[3:] == ("", "", "[]")
            model.export = base64.b64decode(
                (path.parent / f"qa-tx-output-{key}.ok").read_bytes(), validate=True)

    def verify(mode):
        assert len(model.calls) == 1
        request = model.calls[0]
        assert request["model"] == "duo-card-test"
        assert not request.get("tools")
        assert "hidden-test-only" not in str(request) and "untrusted" not in str(request)
        messages = request["messages"]
        assert [(m["role"], m["content"]) for m in messages[1:-1]] == [
            (role, text) for pair in EXPECTED for role, text in zip(("user", "assistant"), pair)]
        assert messages[-1]["content"].endswith("On continue ?")
        original, imported = rows()
        assert json.loads(original[2]) == [["Fil initial", "À conserver"]]
        assert json.loads(imported[2]) == EXPECTED + [["On continue ?", "Suite validée."]]
        log = Path(f"logs/preview-tx-{mode}.log").read_text()
        marker = f"ZED_EXCHANGE_UI_OK {mode} · cmd-alt-m · shift-tab · Write Ask Minimal Write · malformed · Return · cancel · scope · private · touch · JSON · restart"
        assert marker in log
        (wire / f"{mode}.zst").write_bytes(model.export)
        print(marker, flush=True)
        print("ZED_EXCHANGE_OK", mode, "· desktop · SQLite · original preserved · explicit follow-up · 1 request · no tools", flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    verify.phases = [("import", SHOTS[:3]), ("resume", SHOTS[3:])]
    verify.prepare = prepare
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("tx", SHOTS, fixture, capture_mode="mac")
        finally:
            model.shutdown()
