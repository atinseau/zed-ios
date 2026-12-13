from test_preview_project import run

GUIDE = (
    """# Carnet de bord

- [ ] Relire le guide
- [x] Tester la synchronisation

## Démarrage

Ouvrir le **projet** et lancer `cargo test`.

```rust
fn main() {
    println!("Bonjour, Duo !");
}
```

| Module | État |
| --- | --- |
| Éditeur | Prêt |
| Aperçu | En cours |

[Annexe](notes%20duo.md#annexe) · [Fin](#fin)

![hors ligne](https://example.invalid/never.png)

"""
    + "".join(f"### Étape {i}\n\nPréparer la version {i}.\n\n" for i in range(1, 21))
    + "## Fin\n\nTerminé.\n"
)


def markdown_fixture(root):
    docs = root / "docs"
    docs.mkdir()
    main = docs / "guide.md"
    original = GUIDE.replace("\n", "\r\n").encode()
    main.write_bytes(original)
    more = docs / "notes duo.md"
    more.write_text("# Annexe\n\nÉté 🦀\n")

    def verify(mode):
        assert (
            main.read_bytes() == original and more.read_text() == "# Annexe\n\nÉté 🦀\n"
        )
        print(
            "ZED_MARKDOWN_OK",
            mode,
            "GPUI · portrait · size matrix · live · touch · source · tasks · undo · side · follow · scroll · links · blocked · CRLF unchanged",
            flush=True,
        )

    return verify


if __name__ == "__main__":
    run("md", ("single", "side"), markdown_fixture)
