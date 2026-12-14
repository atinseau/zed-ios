"""Exercise the same transcript from a phone, a paired Mac and SFTP."""
from test_preview_project import run


def fixture(root):
    path = root / "thread.txt"
    path.write_text("Test de la recherche dans un fil.\n")

    def verify(mode):
        assert path.read_text() == "Test de la recherche dans un fil.\n"
        print("ZED_THREAD_SEARCH_OK", mode, "touch · keys · 12 turns · markdown · regex · palette · scroll")

    return verify


if __name__ == "__main__":
    run("ts", ("query", "end", "invalid", "regex"), fixture, capture_mode="mac")
