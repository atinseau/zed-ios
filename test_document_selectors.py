"""Inspect exact bytes independently of GPUI in three isolated workspaces."""
from pathlib import Path

from test_preview_project import run


def fixture(root):
    example = root / "example.txt"
    example.write_bytes(b"fn main() {\r\n    run();\n}\r")
    second = root / "second.rs"
    second.write_bytes(b"fn second() {}\r\n")
    stale = root / "external.txt"
    stale.write_bytes(b"before\n")

    def external():
        assert stale.read_bytes() == b"before\n"
        assert example.read_bytes() == "// café 🦀\r\nfn main() {\r\n    run();\r\n}\r\n".encode()
        assert second.read_bytes() == b"fn second() {}\n"
        stale.write_bytes(b"outside\n")

    def verify(mode):
        log = Path(f"logs/preview-ds-{mode}.log").read_text()
        marker = f"ZED_SELECTORS_UI_OK {mode} · cmd-k m · touch · selection · auto · plain · cancel · draft · stale"
        assert marker in log
        assert stale.read_bytes() == b"outside\n"
        assert example.read_bytes() == "// café 🦀\r\nfn main() {\r\n    run();\r\n}\r\n".encode()
        assert second.read_bytes() == b"fn second() {}\n"
        print(marker, flush=True)
        print("ZED_ENDINGS_OK", mode, "· mixed → CRLF · CRLF → LF · UTF-8 · concurrent edit · external preserved", flush=True)

    verify.external = external
    return verify


if __name__ == "__main__":
    run("ds", ("language", "rust", "ending", "conflict"), fixture, capture_mode="mac")
