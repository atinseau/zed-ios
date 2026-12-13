"""Launch only fixture commands on an isolated loopback Mac."""
import json
from test_preview_project import run


def fixture(root):
    (root / ".zed").mkdir()
    tasks = [
        dict(label="Vérifier $ZED_FILENAME", command="/bin/sh", args=["check.sh"], save="current",
             env={"MESSAGE": "Été 🍎"}, shell={"program": "/bin/sh"}),
        dict(label="Observer $ZED_RELATIVE_FILE", command="/bin/sh", args=["wait.sh"],
             tags=["watch"], shell={"program": "/bin/sh"}),
        dict(label="Symbole $ZED_SYMBOL", command="true"),
    ]
    content = "// Projet Duo\n" + json.dumps(tasks, ensure_ascii=False)[:-1] + ",\n]"
    (root / ".zed/tasks.json").write_text(content)
    files = {
        "source.py": "def extra():\r\n    return 0\r\n",
        "cible.py": "# a\r\n  erreur\r\n",
        "check.sh": """printf '%s:%s:%s %s\\n' "$ZED_RELATIVE_FILE" "$ZED_ROW" "$ZED_COLUMN" "$MESSAGE"
if [ ! -e first ]; then
    echo test > first
    echo 'cible.py:2:3: erreur de syntaxe' >&2
    exit 7
fi
echo 'Vérification terminée'
""",
        "wait.sh": "echo 'En attente'\nexec /bin/sleep 25\n",
    }
    for path, text in files.items():
        (root / path).write_bytes(text.encode())
    approvals = []

    async def approve(request):
        names = ["check.sh", "check.sh", "wait.sh"]
        expected = names[len(approvals)]
        assert request["program"] == "/bin/sh" and request["args"] == ["-c", "/bin/sh " + expected]
        assert request["cwd"] == str(root.resolve())
        assert all(k.startswith("ZED_") or k == "MESSAGE" for k in request["env"])
        assert (root / expected).read_text() == files[expected]
        if expected == "check.sh":
            assert request["env"]["ZED_SELECTED_TEXT"] == request["env"]["ZED_SYMBOL"] == "extra"
            assert request["env"]["ZED_RELATIVE_DIR"] == "."
            assert (root / "source.py").read_bytes() == b"def extra():\r\n    return 42\r\n"
        approvals.append(request["env"]["ZED_FILENAME"])
        return True

    def verify(mode):
        for name, text in files.items():
            if mode == "mac" and name == "source.py":
                text = text.replace("return 0", "return 42")
            assert (root / name).read_bytes() == text.encode()
        assert (root / ".zed/tasks.json").read_text() == content
        if mode == "mac":
            assert approvals == ["source.py", "source.py", "cible.py"], approvals
            assert (root / "first").read_text() == "test\n"
            result = "touch · SSH · save · selection · symbol · context · stderr · exit 7 · jump · rerun · exit 0 · stream · cancel"
        else:
            assert not approvals and not (root / "first").exists()
            result = "no execution"
        print("ZED_TASK_OK", mode, "GPUI · keys · JSONC · CRLF ·", result, flush=True)

    verify.task_approval = approve
    return verify


if __name__ == "__main__":
    run("task", ("list", "confirm", "output", "running"), fixture, capture_mode="mac")
