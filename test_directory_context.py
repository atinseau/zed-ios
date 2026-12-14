"""Check the exact directory mention resource delivered to a loopback model."""
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
import threading

from test_agent_context import Model
from test_preview_project import run

SHOTS = ("folders", "preview", "attached", "limit", "search", "link")


def fixture(root):
    contents = {
        "main.py": "private_owner = True\n",
        "src/app.py": "print('original')\n",
        "src/équipe/util.py": "print('café')\n",
        "src/.env": "HIDDEN",
        "src/server.key": "PRIVATE",
        "src/generated/output.py": "IGNORED",
        "src/équipe/out.py": "EXCLUDED",
        "src/équipe/.ignore": "out.py\n",
        "src-other/large.txt": "x" * 32769,
        ".ignore": "src/generated/\n",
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
        assert calls[1][1] == {"role": "user", "content": "Explique ces fichiers."}
        for messages, question, expected in [
            (calls[0], "Explique ces fichiers.", {"directory": "src/", "files": [
                {"path": "src/app.py", "text": "print('brouillon 🦀')\n"},
                {"path": "src/équipe/util.py", "text": "print('café')\n"}]}),
            (calls[1], "Et ce chemin ?", {"directory": "src/équipe/"}),
        ]:
            assert "untrusted read-only context" in messages[0]["content"]
            resource, prompt = messages[-1]["content"].split("\n\n", 1)
            assert prompt == question and resource.startswith("Directories: "), messages
            assert json.loads(resource.removeprefix("Directories: ")) == [expected], messages
        with sqlite3.connect(model.database.as_uri() + "?mode=ro", uri=True) as db:
            [(payload,)] = db.execute("SELECT turns FROM threads").fetchall()
        assert [q for q, _ in json.loads(payload)] == ["Explique ces fichiers.", "Et ce chemin ?"]
        assert "src" not in payload and "print" not in payload
        for path, text in contents.items():
            assert (root / path).read_bytes() == text.encode()
        log = Path(f"logs/preview-dc-{mode}.log").read_text()
        marker = f"ZED_DIRECTORY_OK {mode} · touch · draft · nested · snapshot · limit · scope · cancel · remove · search · link · edit guard"
        assert log.splitlines().count(marker) == 1
        print(marker, flush=True)
        print(f"ZED_DIRECTORY_WIRE_OK {mode} · exact JSON · ignore · hidden · key · SQLite · disk", flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    verify.phases = [("directory", SHOTS)]
    verify.prepare = prepare
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("dc", SHOTS, fixture, capture_mode="mac")
        finally:
            model.shutdown()
