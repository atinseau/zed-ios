"""Run with the offline Qwen companion on loopback. All input is synthetic."""
from test_preview_project import run


def fixture(root):
    files = {
        "repeat.txt": "# Été 🍎\r\nif ready:\r\n    save()\r\nif running:\r\n    stop()\r\nif r",
        "model.py": "def add(a, b):\r\n    return ",
        "credentials.json": "{}",
    }
    for name, text in files.items():
        (root / name).write_bytes(text.encode())

    def verify(mode):
        for name, text in files.items():
            assert (root / name).read_bytes() == text.encode()
        print("ZED_PRED_OK", mode,
              "GPUI · UIKit · touch · keys · local · Qwen · cycle · word · line · full · undo · auto · cancel · stale · excluded · CRLF",
              flush=True)

    return verify


if __name__ == "__main__":
    run("pred", ("ghost", "model"), fixture, capture_mode="mac")
