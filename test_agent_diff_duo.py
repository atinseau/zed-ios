"""End-to-end review of two real project files. All model traffic stays on loopback."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
from test_preview_project import run

gap = "café 🦀\n" * 10
base = {"article.txt": "Titre\n" + gap + "Fin\n", "notes.txt": "bêta\n"}
after = ["Titre\nRésumé 🪶\n" + gap + "Fin.\n", "gamma\n"]


class Model(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers["Content-Length"])
        assert 0 < size < 32768 and self.path == "/v1/chat/completions"
        request = json.loads(self.rfile.read(size))
        assert request["model"] == "duo-review-test" and not request.get("tools")
        message = request["messages"][-1]
        assert message["role"] == "user"
        files = json.loads(message["content"].splitlines()[1])
        assert files == [dict(id=i, path=path, text=text) for i, (path, text) in enumerate(base.items())]
        self.server.calls += 1
        body = json.dumps({"files": [dict(id=i, text=text) for i, text in enumerate(after)]})
        data = json.dumps({"choices": [{"message": {"role": "assistant", "content": body},
                                        "finish_reason": "stop"}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


def fixture(root):
    model.calls = 0
    for path, text in base.items():
        (root / path).write_bytes(text.replace("\n", "\r\n").encode())

    def verify(mode):
        assert model.calls == 2
        for path, text in base.items():
            assert (root / path).read_bytes() == text.replace("\n", "\r\n").encode()
        print("ZED_AGENT_DIFF_OK", mode, "GPUI · touch · keys · palette · keep · reject · undo · stale · batch · Unicode · CRLF · disk unchanged", flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("rv", ("blocks", "menu", "partial", "restore"), fixture, capture_mode="mac")
        finally:
            model.shutdown()
