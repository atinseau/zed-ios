"""Exercise the Agent's persisted reasoning controls against a local Chat Completions server."""
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
import threading
import time

from test_preview_project import run
from test_thread_mention import Model

SHOTS = ("menu", "level", "off", "resume")


def fixture(root):
    original = "answer = 42\n"
    (root / "main.py").write_text(original)
    model.calls = []

    def prepare(phase, path):
        model.database = path
        if phase == "resume":
            with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as db:
                [(profile, thinking)] = db.execute("SELECT profile, thinking FROM threads").fetchall()
            assert profile == "minimal" and json.loads(thinking) == {"Disabled": "high"}

    def verify(mode):
        log = Path(f"logs/preview-th-{mode}.log")
        markers = [
            f"ZED_THINKING_OK {mode} · menu · tap · shortcuts · palette · cycle · pending · save",
            f"ZED_THINKING_RESUME_OK {mode} · SQLite · scoped defaults · new thread",
        ]
        deadline = time.monotonic() + 3
        while markers[-1] not in log.read_text().splitlines() and time.monotonic() < deadline:
            time.sleep(.05)
        for marker in markers:
            assert log.read_text().splitlines().count(marker) == 1
        levels = [None, "xhigh", "max", "minimal", "low", "medium", "high", "none", "high"]
        assert len(model.calls) == len(levels), len(model.calls)
        for call, level in zip(model.calls, levels, strict=True):
            assert "tools" not in call and "service_tier" not in call
            assert ("reasoning_effort" in call) == (level is not None)
            assert call.get("reasoning_effort") == level
            assert call["messages"][-1]["content"].endswith("Essai " + (level or "auto"))
        assert len(model.calls[-1]["messages"]) == 2
        with sqlite3.connect(model.database.as_uri() + "?mode=ro", uri=True) as db:
            rows = db.execute("SELECT profile,thinking,turns FROM threads").fetchall()
        assert sorted(len(json.loads(turns)) for _, _, turns in rows) == [1, 8]
        assert all(profile == "minimal" and json.loads(value) == {"Enabled": "high"}
                   for profile, value, _ in rows)
        assert (root / "main.py").read_text() == original
        for marker in markers:
            print(marker, flush=True)
        print(f"ZED_THINKING_WIRE_OK {mode} · omitted · xhigh · max · minimal · low · medium · high · none · high", flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    verify.phases = [("set", SHOTS[:3]), ("resume", SHOTS[3:])]
    verify.prepare = prepare
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("th", SHOTS, fixture, capture_mode="mac")
        finally:
            model.shutdown()
