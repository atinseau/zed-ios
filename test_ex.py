"""Verify Ex operations against real bytes in disposable Duo projects."""
from test_preview_project import run


def fixture(root):
    path = root / "notes.txt"
    original = "Zulu 12 12\r\nalpha 12\r\nÉté 🍎 12\r\n"
    path.write_bytes(original.encode())
    peer = root / "autre.txt"
    peer.write_bytes(b"Pair\r\n")

    def verify(mode):
        assert path.read_bytes() == original.replace("12", "34").encode()
        assert peer.read_bytes() == b"Second\r\n"
        print(
            "ZED_EX_OK", mode,
            "UIKit · touch · history · panels · marks · options · regex · captures · count · visual · confirm · cancel · stale · sort · undo · tabs · save · close · CRLF",
            flush=True,
        )

    return verify


if __name__ == "__main__":
    run("ex", ("command", "confirm"), fixture, capture_mode="mac")
