"""Check the real GPUI SVG and table views against disposable projects."""

from test_preview_project import run


def fixture(root):
    chart = """<svg width="300" height="185" viewBox="0 0 300 185" xmlns="http://www.w3.org/2000/svg">
<rect width="300" height="185" fill="#151c2c" rx="14"/>
<text x="20" y="30" fill="#d9e3ff" font-size="15" font-weight="600">Activité · 7 jours</text>
<path d="M25 57H275M25 95H275M25 133H275" stroke="#384158"/>
<path d="M25 115L66 102L108 110L150 74L192 86L234 68L275 50V133H25Z" fill="#5799ff" opacity=".23"/>
<path d="M25 115L66 102L108 110L150 74L192 86L234 68L275 50" fill="none" stroke="#65aaff" stroke-width="3"/>
<circle cx="275" cy="50" r="5" fill="#5cdbb5"/>
<text x="25" y="160" fill="#a2b3cf" font-size="12">Lun.</text>
<text x="246" y="160" fill="#a2b3cf" font-size="12">Dim.</text>
</svg>"""
    records = '{"ville":"Lyon","valeur":23}\n{"ville":"Paris","note":"café"}\n'
    values = [
        "Lyon,23,10,Est",
        "Paris,17,7,Nord",
        '"Nice, FR",21,13,Sud',
        "Orléans,16,5,Centre",
        "Nantes,18,11,Ouest",
        "Brest,14,9,Ouest",
    ]
    files = {
        "activité.svg": chart,
        "suite.SVG": chart.replace("#151c2c", "#175843"),
        "externe.svg": '<svg xmlns="http://www.w3.org/2000/svg"><image href="file:///not-allowed.png"/></svg>',
        "mesures.csv": "Ville,Max,Min,Zone\n" + "\n".join(values * 5) + "\n",
        "deux.tsv": "a\tb\n1\t2\n",
        "trois.ssv": "a;b\n1;2\n",
        "quatre.psv": "a|b\n1|2\n",
        "cinq.jsonl": records,
        "six.ndjson": records,
        "erreur.jsonl": records + "{bad}\n",
    }
    originals = {
        root / name: source.replace("\n", "\r\n").encode()
        for name, source in files.items()
    }
    for path, data in originals.items():
        path.write_bytes(data)

    def verify(mode):
        for path, data in originals.items():
            assert path.read_bytes() == data, path
        print(
            "ZED_DATA_PREVIEW_OK",
            mode,
            "GPUI · portrait · SVG · live · follow · blocked · CSV/TSV/SSV/PSV/JSONL/NDJSON · touch · selection · invalid · CRLF",
            flush=True,
        )

    return verify


if __name__ == "__main__":
    run("data", ("svg", "grid"), fixture)
