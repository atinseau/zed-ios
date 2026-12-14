"""Loopback Chat Completions with a saved-file change after authorization."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
from test_preview_project import run


class Model(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers["Content-Length"])
        assert 0 < size < 32768 and self.path == "/v1/chat/completions"
        request = json.loads(self.rfile.read(size))
        assert request["model"] == "duo-card-test"
        self.server.calls.append(request)
        n = len(self.server.calls)
        answers = {1: "Un service de configuration.", 5: ("Les paramètres sont cohérents.\n\n"
                       + "\n\n".join(f"Contrôle {n} terminé." for n in range(1, 16))),
                   6: "Vérification terminée."}
        tools = {2: ("read_file", {"path": "config.py"}),
                 3: ("read_file", {"path": "local.py"}),
                 4: ("grep", {"regex": "FIBRE"})}
        if n == 3:
            (self.server.root / "config.py").write_text("modifié = 2\n")
        if n in tools:
            name, args = tools[n]
            message = {"role": "assistant", "content": None, "tool_calls": [
                {"id": f"tool-{n}", "type": "function",
                 "function": {"name": name, "arguments": json.dumps(args)}}]}
            finish = "tool_calls"
        else:
            message = {"role": "assistant", "content": answers[n]}
            finish = "stop"
        data = json.dumps({"choices": [{"message": message, "finish_reason": finish}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


def fixture(root, model, *, report=True):
    model.root = root
    model.calls = []
    (root / "main.py").write_text("from config import service\n")
    (root / "config.py").write_text("service = 'nébuleuse'\n# **texte brut**\n")
    (root / "local.py").write_text("local = 'invisible17'\n")
    (root / "network.py").write_text("FIBRE = 'solstice21'\n")

    def verify(mode):
        calls = model.calls
        assert len(calls) == 6
        results = [r["messages"][-1] for r in calls[2:5]]
        assert [m["tool_call_id"] for m in results] == ["tool-2", "tool-3", "tool-4"]
        assert "nébuleuse" in results[0]["content"] and "modifié" not in results[0]["content"]
        assert results[1]["content"].startswith("Permission denied")
        assert "solstice21" in results[2]["content"]
        assert "invisible17" not in str(calls)
        following = calls[-1]["messages"]
        assert not any(m["role"] == "tool" or "tool_calls" in m for m in following)
        assert not any(s in str(following) for s in ("nébuleuse", "solstice21", "local.py"))
        assert (root / "config.py").read_text() == "modifié = 2\n"
        if report:
            print("ZED_TOOL_CARDS_OK", mode, "touch · keys · labels · expand · collapse · snapshot · grep · denial · stale · SQLite · no resend", flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("tc", ("closed", "open", "denied", "grep"), lambda root: fixture(root, model), capture_mode="mac")
        finally:
            model.shutdown()
