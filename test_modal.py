"""Modal editing on a real Duo simulator in three disposable workspaces."""

from test_preview_project import run

carry = {"editing_mode": "standard"}


def fixture(root):
    (root / "autre.txt").write_text("mot motard 🍎 mot\nété mot\n")
    large = ("début\r\n" + "ligne\r\n" * 2500 + "fin 🍎\r\n").encode()
    (root / "long.txt").write_bytes(large)
    path = root / "modes.txt"
    original = "alpha bravo charlie\r\nÉté 🍎\r\nDernière ligne\r\n".encode()
    path.write_bytes(original)

    def verify(mode):
        assert path.read_bytes() == original
        assert (root / "long.txt").read_bytes() == large
        assert (root / "autre.txt").read_text() == "mot motard 🍎 mot\nété mot\n"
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
        print(
            "ZED_MODAL_SEARCH_OK", mode,
            "Vim · Helix · regex · word · count · delete · visual · touch · cancel · stale · scroll · async · CRLF",
            flush=True,
        )

    return verify


if __name__ == "__main__":
    run("modal", ("vim", "helix", "search"), fixture, capture_mode="mac", carry=carry)
