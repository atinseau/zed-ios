"""Exercise Zed's persistent outline with a live local or SSH editor."""
import time
from pathlib import Path

from test_preview_project import run

SHOTS = ("panel", "folded", "filter", "pin", "scroll")


def fixture(root):
    source = """class Cache:
    def charger(self, clé):
        return self.données.get(clé)

    def enregistrer(self, clé, valeur):
        self.données[clé] = valeur


class Projet:
    def ouvrir(self):
        return Cache()

"""
    for number in range(40):
        source += f"\ndef calcul_{number:02}(valeur):\n    return valeur + {number}\n"
    files = {"main.py": source, "autre.py": "def autre():\n    return 42\n"}
    for path, content in files.items():
        (root / path).write_text(content)

    def verify(mode):
        marker = f"ZED_OUTLINE_OK {mode} · touch · GPUI · palette · draft · stale · pin · parent · collapse · filter · UTF-8 · Vim · half page · top center bottom"
        log = Path(f"logs/preview-ol-{mode}.log")
        deadline = time.monotonic() + 3
        while marker not in log.read_text().splitlines() and time.monotonic() < deadline:
            time.sleep(.05)
        assert log.read_text().splitlines().count(marker) == 1
        for path, original in files.items():
            assert (root / path).read_text() == original
        print(marker, flush=True)
        print(f"ZED_OUTLINE_DISK_OK {mode} · 2 originals unchanged", flush=True)

    return verify


if __name__ == "__main__":
    run("ol", SHOTS, fixture, capture_mode="mac")
