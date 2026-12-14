"""Exercise tab activation and closing across real local and SSH workspaces."""
from pathlib import Path

from test_preview_project import run


def fixture(root):
    files = {
        "api/routes.py": "def home():\n    return 'Duo'\n",
        "tests/routes.py": "def test_home():\n    assert home() == 'Duo'\n",
        "main.py": "from api.routes import home\n\nprint(home())\n",
        "NOTES.md": "# Routes\n\n- Accueil\n",
    }
    for path, content in files.items():
        (root / path).parent.mkdir(exist_ok=True)
        (root / path).write_text(content)

    def verify(mode):
        marker = f"ZED_SWITCH_OK {mode} · MRU · reverse · UIKit · release · fuzzy · touch · pane · all · here · clone · pin · dirty"
        assert Path(f"logs/preview-sw-{mode}.log").read_text().splitlines().count(marker) == 1
        for path, original in files.items():
            assert (root / path).read_text() == original
        print(marker, flush=True)
        print(f"ZED_SWITCH_DISK_OK {mode} · 4 originals unchanged", flush=True)

    return verify


if __name__ == "__main__":
    run("sw", ("recent", "search", "all", "protected"), fixture, capture_mode="mac")
