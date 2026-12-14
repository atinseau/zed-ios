"""Check the exact diagnostic context sent to a loopback model on the Duo."""
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
import threading

from test_agent_context import Model
from test_preview_project import run

SHOTS = ("levels", "errors", "warnings", "both", "stale")


def fixture(root):
    sources = {
        "main.py": "# privé\n# devis 🦀\n# quantité\nprix: int = 1\n# euros\n# fin\n# secret\n",
        "closed.py": "# privé\n# système\n# dépendance\nimport os\n# test\n# fin\n# secret\n",
        "other.py": "# privé\nsecret = 42\n",
    }
    for path, text in sources.items():
        (root / path).write_text(text)
    model.calls = []

    def prepare(phase, path):
        model.database = path

    def verify(mode):
        calls = model.calls
        assert all((root / p).read_text() == text for p, text in sources.items())
        if mode != "mac":
            marker = f"ZED_AGENT_LOCAL_EXCERPTS_OK {mode} · Taplo · HTML · UTF-16"
            assert Path(f"logs/preview-ad-{mode}.log").read_text().splitlines().count(marker) == 1
            assert not calls
            print("ZED_AGENT_DIAGNOSTICS_OK", mode, "Taplo · HTML · UTF-16 · no provider request", flush=True)
            return
        marker = "ZED_AGENT_DIAGNOSTICS_UI_OK mac · levels · touch · draft · edit guard · stale · detach"
        assert Path("logs/preview-ad-mac.log").read_text().splitlines().count(marker) == 1
        assert [len(m) for m in calls] == [2, 4, 6, 8], calls
        prompts = ["Explique les erreurs.", "Et les avertissements ?", "Résume les deux.", "Sans contexte."]
        for i, messages in enumerate(calls):
            content = messages[-1]["content"]
            assert content.endswith(prompts[i])
            assert [m["content"] for m in messages[1:-1:2]] == prompts[:i]
            if i == 3:
                assert content == prompts[i]
                continue
            assert "untrusted data" in messages[0]["content"]
            assert content.startswith("Diagnostics: ")
            for path, lines, kind, expected in [
                ("main.py", "# devis 🦀\n# quantité\nprix: int = 'texte'\n// error: ", "# euros", i != 1),
                ("closed.py", "# système\n# dépendance\nimport os\n// warning: ", "# test", i != 0),
            ]:
                for fragment in (path, lines, kind):
                    assert (fragment in content) == expected, content
        assert all(s not in str(calls) for s in ("privé", "secret", "other.py", "Bloqué", "prix = 42"))
        with sqlite3.connect(model.database.as_uri() + "?mode=ro", uri=True) as db:
            [(payload,)] = db.execute("SELECT turns FROM threads").fetchall()
        assert [q for q, _ in json.loads(payload)] == prompts
        assert "import os" not in payload and "prix" not in payload
        print(marker, flush=True)
        print("ZED_AGENT_DIAGNOSTICS_OK mac · draft + closed · ±2 lines · provider · history · SQLite · disk unchanged", flush=True)

    verify.endpoint = f"http://127.0.0.1:{model.server_port}/v1/chat/completions"
    verify.phases = [("mentions", SHOTS)]
    verify.prepare = prepare
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("ad", SHOTS, fixture, capture_mode="mac")
        finally:
            model.shutdown()
