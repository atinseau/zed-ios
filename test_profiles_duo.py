"""Exercise agent profile enforcement with a loopback-only Chat Completions fixture."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
from test_preview_project import run


class Model(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers["Content-Length"])
        assert 0 < size < 32768 and self.path == "/v1/chat/completions"
        request = json.loads(self.rfile.read(size))
        self.server.calls.append(request)
        msg = request["messages"][-1]
        answer = {"role": "assistant", "content": "Bien reçu"}
        finish = "stop"
        if msg["role"] == "user":
            prompt = msg["content"].splitlines()[-1]
            if prompt in ("forbidden", "permitted"):
                name, args = (("read_file", {"path": "hidden.py"}) if prompt == "forbidden"
                              else ("grep", {"regex": "demo"}))
                answer = {"role": "assistant", "content": None, "tool_calls": [
                    {"id": "test-call", "type": "function",
                     "function": {"name": name, "arguments": json.dumps(args)}}]}
                finish = "tool_calls"
        data = json.dumps({"choices": [{"message": answer, "finish_reason": finish}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


def fixture(root):
    model.calls = []
    (root / "profile.py").write_text("demo = 5\n")
    (root / "hidden.py").write_text("non_partage = 4242\n")

    def verify(mode):
        calls = model.calls
        assert len(calls) == 5
        assert all(req["model"] == "duo-profile-test" for req in calls)
        assert "non_partage" not in json.dumps(calls)
        assert "tools" not in calls[0]
        names = [{tool["function"]["name"] for tool in req["tools"]} for req in calls[1:]]
        assert names == [{"grep", "read_file", "list_directory", "find_path"},
                         {"grep"}, {"grep"}, {"grep"}], names
        reply = calls[-1]["messages"][-1]
        assert reply["role"] == "tool" and reply["content"].startswith("Permission denied")
        assert (root / "profile.py").read_text() == "demo = 5\n"
        print("ZED_PROFILES_OK", mode, "GPUI · touch · keys · palette · Write · Ask · Minimal · duplicate · grep · blocked read_file · refusal · SQLite · scope" +
              (" · restart · rename · delete" if mode == "mac" else ""), flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    return verify


def probe_model():
    import http.client

    def send(turns):
        client = http.client.HTTPConnection("127.0.0.1", 18517, timeout=30)
        try:
            body = json.dumps(dict(model="default_model", messages=turns,
                                   tools=[dict(type="function", function=dict(name="grep"))]))
            client.request("POST", "/v1/chat/completions", body,
                           {"Content-Type": "application/json"})
            response = client.getresponse()
            return response.status, response.read()
        finally:
            client.close()

    turns = [dict(role="system", content="Answer the question using the matching line."),
             dict(role="user", content="File profile.py:\ndemo = 5\n\n/grep DEMO_VALUE")]
    status, payload = send(turns)
    assert status == 200
    reply = json.loads(payload)["choices"][0]["message"]
    call, = reply["tool_calls"]
    assert call["function"]["name"] == "grep"
    assert json.loads(call["function"]["arguments"]) == {"regex": "DEMO_VALUE"}
    turns.extend([dict(role="assistant", content="", tool_calls=[call]),
                  dict(role="tool", tool_call_id=call["id"], content="src/example.py:10 DEMO_VALUE = 617")])
    status, result = send(turns)
    assert status == 200 and "617" in json.loads(result)["choices"][0]["message"]["content"]
    call["function"] = dict(name="read_file", arguments='{"path":"profile.py"}')
    assert send(turns)[0] == 400
    print("ZED_PROFILES_MODEL_OK Qwen · grep · 617 · read_file refused")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--model"]:
        probe_model()
        raise SystemExit(0)
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("ap", ("select", "manage", "refused", "permission"), fixture, capture_mode="mac")
        finally:
            model.shutdown()
