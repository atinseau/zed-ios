"""Modal editing on a real Duo simulator in three disposable workspaces."""

from test_preview_project import run

carry = {"editing_mode": "standard"}


def fixture(root):
    (root / "autre.txt").write_text("Autre onglet\n")
    path = root / "modes.txt"
    original = "alpha bravo charlie\r\nÉté 🍎\r\nDernière ligne\r\n".encode()
    path.write_bytes(original)

    def verify(mode):
        assert path.read_bytes() == original
        assert (root / "autre.txt").read_text() == "Autre onglet\n"
        assert (
            carry["editing_mode"]
            == {"local": "vim", "mac": "helix", "sftp": "standard"}[mode]
        ), carry
        print(
            "ZED_MODAL_OK",
            mode,
            "Vim · Helix · GPUI · UIKit · touch · count · tabs · restart · undo · UTF16 · CRLF",
            flush=True,
        )

    return verify


if __name__ == "__main__":
    run("modal", ("vim", "helix"), fixture, capture_mode="mac", carry=carry)
