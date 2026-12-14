"""Open, preview and split real files from the GPUI project panel."""
import time
from pathlib import Path

from test_preview_project import run


def fixture(root):
    files = {
        "main.py": b"from calcul import total\n\nprix = [12, 8, 24]\nprint(total(prix))\n",
        "config.py": b"port = 8000\n",
        "calcul.py": b"def total(prix):\n    return sum(prix)\n",
        "service.py": b"from config import port\n",
        "stale.py": b"enabled = False\n",
        "bad.bin": bytes([255, 254, 0]),
        "guide.md": """# Projet Duo

Une même base de code sur le Mac et le Duo.

## Démarrage

1. Ouvrir le dossier du projet.
2. Vérifier la configuration dans `config.py`.
3. Lancer les tests.

```python
from calcul import total

assert total([12, 8, 24]) == 44
```

- [x] Préparer le projet
- [ ] Relire les changements
""".encode(),
        "diagramme.svg": b"""<svg xmlns="http://www.w3.org/2000/svg" width="520" height="288" viewBox="0 0 520 288">
<rect width="520" height="288" rx="28" fill="#141b28"/>
<g fill="none" stroke="#6888ac" stroke-width="4">
<path d="M66 144H208Q240 144 240 112V96Q240 64 272 64H455M240 112V192Q240 224 272 224H455"/>
<path stroke="#69adff" d="M66 144H208Q240 144 240 112V96Q240 64 272 64H455"/>
</g>
<g stroke="#141b28" stroke-width="6">
<circle cx="66" cy="144" r="20" fill="#97b1cb"/>
<circle cx="160" cy="144" r="20" fill="#69adff"/>
<circle cx="316" cy="64" r="20" fill="#69adff"/>
<circle cx="450" cy="64" r="25" fill="#83d7b4"/>
<circle cx="316" cy="224" r="20" fill="#8895af"/>
<circle cx="450" cy="224" r="20" fill="#8895af"/>
</g></svg>""",
    }
    for number in range(52):
        files[f"module-{number:02d}.py"] = f"index = {number}\n".encode()
    for path, content in files.items():
        (root / path).write_bytes(content)

    def verify(mode):
        marker = f"ZED_TREE_OPEN_OK {mode} · touch · GPUI · preview · permanent · stale · failure · Markdown · SVG · split · mirror · Vim · half page · top center bottom · dirty"
        # The app signals completion on disk before simctl always drains stderr.
        log = Path(f"logs/preview-eo-{mode}.log")
        deadline = time.monotonic() + 3
        while True:
            lines = log.read_text().splitlines()
            if marker in lines or time.monotonic() >= deadline:
                break
            time.sleep(0.05)
        assert lines.count(marker) == 1, (mode, lines[-4:])
        for direction in ("right", "down"):
            pairs = [line for line in lines if line.startswith(f"ZED_ENTRY_PAIR_OK {mode} {direction} · ")]
            assert len(pairs) == 1, pairs
            print(pairs[0], flush=True)
        for path, original in files.items():
            assert (root / path).read_bytes() == original
        print(marker, flush=True)
        print(f"ZED_TREE_OPEN_DISK_OK {mode} · {len(files)} originals unchanged", flush=True)

    return verify


if __name__ == "__main__":
    run("eo", ("options", "markdown", "svg", "right", "down", "scroll"), fixture, capture_mode="mac")
