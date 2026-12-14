"""Exercise an actual .ipynb, with exact approval only for the test project."""
import json
from pathlib import Path
from test_preview_project import run

SEED = "x = 40"
ADD = "x + 2"
DELAY = "import time\ntime.sleep(1.5)\nprint('ancien')"
PNG = "from IPython.display import Image\nImage(filename='logo.png')"
SLEEP = "import time\ntime.sleep(60)"


def fixture(root):
    path = root / "demo.ipynb"
    icon = Path(__file__).parent / "build/Zed.app/AppIcon60x60@2x.png"
    (root / "logo.png").write_bytes(icon.read_bytes())
    meta = {"kernelspec": {"language": "python", "name": "python3",
                           "display_name": "Python 3"}, "custom": {"version": 42}}
    cells = [
        {"cell_type": "markdown", "id": "intro", "metadata": {"tags": ["intro"]},
         "source": ["# Mesures\n", "Définir **x** puis calculer la somme."]},
        {"cell_type": "code", "id": "a", "metadata": {}, "source": [SEED],
         "outputs": [], "execution_count": None},
        {"cell_type": "code", "id": "b", "metadata": {}, "source": ["x + 1"],
         "outputs": [], "execution_count": None},
    ]
    path.write_text(json.dumps(dict(nbformat=4, nbformat_minor=5, cells=cells,
                                    metadata=meta), ensure_ascii=False) + "\n")
    expected = [[SEED, ADD], [ADD], [SLEEP], [DELAY], [PNG], [ADD], [SEED, ADD]]
    calls = []

    async def approve(request):
        assert request["path"] == path.name and request["cwd"] == str(root)
        assert request["cells"] == expected[len(calls)], request
        assert request["existing_session"] == (len(calls) in (1, 2, 3, 4, 6))
        calls.append(request["cells"])
        return True

    def verify(mode):
        assert calls == (expected if mode == "mac" else []), calls
        new = json.loads((root / "nouveau.ipynb").read_text())
        assert new["nbformat"] == 4 and len(new["cells"]) == 1
        assert new["cells"][0]["source"] == []
        data = json.loads(path.read_text())
        assert data["metadata"] == meta
        intro, first, last = data["cells"]
        assert intro == cells[0] and first["id"] == "a" and first["source"] == [SEED]
        assert last["id"] == "b" and last["source"] == [ADD]
        if mode == "mac":
            assert last["outputs"][0]["data"]["text/plain"] == "42"
            assert last["execution_count"] == 3 and first["execution_count"] == 2
        else:
            assert last["outputs"] == [] and first == cells[1]
        result = ("SSH · RunAll · advance · 42 · clear · interrupt · stale · PNG · restart · NameError · stop"
                  if mode == "mac" else "unpaired · no execution")
        print("ZED_NOTEBOOK_OK", mode, "GPUI · touch · keys · JSON · create · edit · move · add · delete · undo · save · reopen ·", result, flush=True)

    verify.repl_approval = approve
    return verify


if __name__ == "__main__":
    run("nb", ("start", "menu", "edit", "result", "png", "reopen"), fixture, capture_mode="mac")
