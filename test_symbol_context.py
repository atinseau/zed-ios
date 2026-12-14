"""Verify the exact source lines delivered by the Duo Agent for project symbols."""
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
import threading
import time

from test_agent_context import Model
from test_preview_project import run

SHOTS = ("list", "search", "preview", "only", "closed", "multiple")


def fixture(root):
    contents = {
        "main.py": "original = True\n",
        "lib/prix.py": "private_before = True\r\ndef price():\r\n    return 'fermé'\r\nprivate_after = 4\r\n",
        "lots.py": "".join(f"def helper_{i}():\n    pass\n\n" for i in range(10)),
        ".private.py": "def price(): pass\n",
        "generated/test.py": "def price(): pass\n",
        ".ignore": "generated/\n",
    }
    for path, text in contents.items():
        (root / path).parent.mkdir(exist_ok=True, parents=True)
        (root / path).write_bytes(text.encode())
    model.calls = []

    def prepare(phase, path):
        model.database = path

    def verify(mode):
        calls = model.calls
        assert [len(m) for m in calls] == [2, 4], calls
        assert calls[1][1] == {"role": "user", "content": "Explique la méthode."}
        draft = {"path": "main.py", "symbol": "price", "start_line": 3, "end_line": 4,
                 "text": "    def price(self):\n        return 'café 🦀'\n"}
        closed = {"path": "lib/prix.py", "symbol": "price", "start_line": 2, "end_line": 3,
                  "text": "def price():\n    return 'fermé'\n"}
        for messages, question, expected in [
            (calls[0], "Explique la méthode.", [draft]),
            (calls[1], "Compare les deux.", [closed, draft]),
        ]:
            assert "untrusted read-only source excerpts" in messages[0]["content"]
            resource, prompt = messages[-1]["content"].split("\n\n", 1)
            assert prompt == question and resource.startswith("Symbols: "), messages
            assert json.loads(resource.removeprefix("Symbols: ")) == expected, messages
        with sqlite3.connect(model.database.as_uri() + "?mode=ro", uri=True) as db:
            [(payload,)] = db.execute("SELECT turns FROM threads").fetchall()
        assert [q for q, _ in json.loads(payload)] == ["Explique la méthode.", "Compare les deux."]
        assert "price" not in payload and "return" not in payload
        for path, text in contents.items():
            assert (root / path).read_bytes() == text.encode()
        log = Path(f"logs/preview-smx-{mode}.log")
        marker = f"ZED_SYMBOL_CONTEXT_OK {mode} · touch · GPUI · paging · search · homonyms · nested · closed · snapshot · draft · scope · cancel · remove · dedup · edit guard"
        deadline = time.monotonic() + 3
        while marker not in log.read_text().splitlines() and time.monotonic() < deadline:
            time.sleep(.05)
        assert log.read_text().splitlines().count(marker) == 1
        print(marker, flush=True)
        print(f"ZED_SYMBOL_CONTEXT_WIRE_OK {mode} · exact JSON · Unicode · CRLF · ignore · hidden · history · SQLite · disk", flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    verify.phases = [("symbols", SHOTS)]
    verify.prepare = prepare
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("smx", SHOTS, fixture, capture_mode="mac")
        finally:
            model.shutdown()
