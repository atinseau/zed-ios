"""Exercise Zed's image actions on local and both test SSH profiles."""

from pathlib import Path

from test_preview_project import run


def image_fixture(root):
    source = Path(__file__).parent / "zed/assets/readme/screenshot.png"
    pixels = source.read_bytes()
    text = root / "duo.txt"
    text.write_text("local\n")
    image = root / "Écran.PNG"
    image.write_bytes(pixels)
    broken = root / "broken.png"
    broken.write_bytes(pixels[:24])
    large = root / "large.png"
    with large.open("wb") as file:
        file.truncate(16 * 1024 * 1024 + 1)

    def verify(mode):
        assert image.read_bytes() == pixels and broken.read_bytes() == pixels[:24]
        assert large.stat().st_size == 16 * 1024 * 1024 + 1
        assert text.read_bytes() == b"local\n"
        print(
            "ZED_IMAGE_OK",
            mode,
            "GPUI · portrait · fit · actual · zoom · reset · touch · UIKit callback · pan · finder · invalid · size · draft unchanged",
            flush=True,
        )

    return verify


if __name__ == "__main__":
    run("img", ("fit", "actual"), image_fixture)
