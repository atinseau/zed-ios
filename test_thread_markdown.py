"""Exercise OpenActiveThreadAsMarkdown from the Duo menu, palette and GPUI."""
from http.server import ThreadingHTTPServer
import threading

from test_preview_project import run
from test_tool_cards import Model, fixture as tool_fixture


def fixture(root):
    check_requests = tool_fixture(root, model, report=False)
    (root / "collision.md").write_text("à préserver\n")
    files = set(root.iterdir())

    def verify(mode):
        check_requests(mode)
        assert set(root.iterdir()) == files | {root / "conversation.md", root / "suite.md"}
        assert (root / "collision.md").read_text() == "à préserver\n"
        assert (root / "main.py").read_text() == "from config import service\n"
        md = (root / "conversation.md").read_text()
        assert md.startswith("<!-- deuxième sauvegarde -->\n# Revue locale\n\n## User\n\n")
        assert md.count("## User\n\n") == md.count("## Assistant\n\n") == 2
        assert md.count("**Tool Call:") == 3 and md.count("nébuleuse") == 1
        assert "solstice21" in md and "invisible17" not in md
        second = (root / "suite.md").read_text()
        assert second.startswith("# Suite\n## User") and second.endswith("Vérification terminée.\n\n")
        assert "nébuleuse" not in second and "solstice21" not in second
        assert "Revue locale" not in str(model.calls)
        print("ZED_THREAD_MARKDOWN_OK", mode, "touch · palette · GPUI · draft · tools · refusal · collision · save all · second save · preview · discard · concurrent edit · close · no resend", flush=True)

    verify.endpoint = check_requests.endpoint
    return verify


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        threading.Thread(target=model.serve_forever, daemon=True).start()
        try:
            run("om", ("menu", "draft", "save", "preview"), fixture, capture_mode="mac")
        finally:
            model.shutdown()
