"""Format only the staged UTF-8 draft. No commands or executable paths come from the client."""

import asyncio
import hashlib
import os
import signal
import sys
import tomllib
from pathlib import Path
from tempfile import TemporaryDirectory

from paired_lsp import RUST_PROFILE, NavigationError, byte_index, to_position


def options_for(settings, source, selection):
    if not isinstance(settings, dict):
        raise NavigationError("Options de formatage absentes.")
    width = settings.get("tabSize")
    spaces = settings.get("insertSpaces")
    if type(width) is not int or not 1 <= width <= 32 or type(spaces) is not bool:
        raise NavigationError("Indentation invalide.")
    options = {"tabSize": width, "insertSpaces": spaces}
    if not selection:
        for key in (
            "trimTrailingWhitespace",
            "insertFinalNewline",
            "trimFinalNewlines",
        ):
            if type(settings.get(key)) is bool:
                options[key] = settings[key]
    spans = settings.get("ranges")
    if not isinstance(spans, list) or not (
        1 <= len(spans) <= 64 if selection else not spans
    ):
        raise NavigationError("Sélection invalide ou trop de plages.")
    ranges = []
    previous = -1
    for span in spans:
        if not isinstance(span, dict):
            raise NavigationError("Plage de formatage invalide.")
        start, end = span.get("start"), span.get("end")
        if (
            type(start) is not int
            or type(end) is not int
            or not 0 <= start <= end
            or start < previous
        ):
            raise NavigationError("Plages de formatage incompatibles.")
        ranges.append(
            {"start": to_position(source, start), "end": to_position(source, end)}
        )
        previous = end
    return options, ranges


def apply_edits(source, changes):
    lines = source.split("\n")
    starts = [0]
    for line in lines[:-1]:
        starts.append(starts[-1] + len(line.encode()) + 1)

    def index(point):
        row = point["line"]
        if type(row) is not int or not 0 <= row < len(lines):
            raise NavigationError("Ligne de formatage invalide.")
        return starts[row] + byte_index(lines[row], point["character"])

    edits = set()
    for change in changes:
        if (
            not isinstance(change, dict)
            or set(change) != {"range", "newText"}
            or not isinstance(change["newText"], str)
        ):
            raise NavigationError("Édition de formatage invalide.")
        span = change["range"]
        start, end = index(span["start"]), index(span["end"])
        text = change["newText"].replace("\r\n", "\n")
        if start > end or "\r" in text or "\0" in text:
            raise NavigationError("Édition de formatage invalide.")
        edits.add((start, end, text.encode()))
    raw = source.encode()
    result = bytearray()
    last, offset = -1, 0
    for start, end, text in sorted(edits):
        if start < offset or start == last:
            raise NavigationError("Les éditions de formatage se chevauchent.")
        result.extend(raw[offset:start])
        result.extend(text)
        last, offset = start, end
    result.extend(raw[offset:])
    return result.decode()


async def lsp_format(rpc, uri, source, options, ranges):
    method = "rangeFormatting" if ranges else "formatting"
    capability = (
        "documentRangeFormattingProvider" if ranges else "documentFormattingProvider"
    )
    if rpc.capabilities.get(capability) in (None, False):
        raise NavigationError("Formatage indisponible sur ce serveur de langage.")
    params = {"textDocument": {"uri": uri}, "options": options}
    edits = []
    for span in ranges or [None]:
        if span is not None:
            params["range"] = span
        changes = await rpc.request("textDocument/" + method, params)
        if changes is not None:
            if not isinstance(changes, list) or len(changes) + len(edits) > 50000:
                raise NavigationError("Réponse de formatage trop volumineuse.")
            edits.extend(changes)
    return apply_edits(source, edits)


def edition(path, manifests):
    for folder in Path(path).parents:
        if folder in manifests:
            try:
                value = (
                    tomllib.loads(manifests[folder]).get("package", {}).get("edition")
                )
            except (ValueError, AttributeError, RecursionError):
                continue
            if value in ("2015", "2018", "2021", "2024"):
                return value
    return "2021"


async def run_filter(binary, args, source, rust):
    if not binary.is_file() or not os.access(binary, os.X_OK):
        raise NavigationError(f"{binary.name} absent. Exécutez setup.sh sur le Mac.")
    # Feed stdin in a separate empty directory. Project config, child modules and
    # dependency scripts must never be discovered while formatting an untrusted file.
    with TemporaryDirectory(prefix="zed-format-") as directory:
        root = Path(directory).resolve()
        profile = RUST_PROFILE
        if rust:
            profile += '\n(allow file-read* (subpath (param "LIB")))'
        argv = ["/usr/bin/sandbox-exec", "-D", f"ROOT={root}", "-D", f"BIN={binary}"]
        if rust:
            argv += ["-D", f"LIB={binary.parents[1]}/lib"]
        process = await asyncio.create_subprocess_exec(
            *argv,
            "-p",
            profile,
            str(binary),
            *args,
            cwd=root,
            start_new_session=True,
            env={
                "HOME": str(root),
                "TMPDIR": str(root),
                "PATH": "/usr/bin:/bin",
                "LANG": "en_US.UTF-8",
            },
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
        )
        try:
            stdout, _ = await process.communicate(source.encode())
        finally:
            if process.returncode is None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                await process.wait()
        if process.returncode != 0:
            raise NavigationError(
                f"{binary.name} ne peut pas formater ce fichier. Vérifiez la syntaxe."
            )
        return stdout.decode()


async def native_format(server, path, source, options, ranges, manifests):
    tools = Path(sys.prefix).resolve()
    width = options["tabSize"]
    spaces = options["insertSpaces"]
    if server == "rust-analyzer":
        if ranges:
            raise NavigationError("rustfmt ne prend pas en charge les sélections.")
        binary = (
            tools.parent / ".rustup/toolchains/1.100.0-aarch64-apple-darwin/bin/rustfmt"
        )
        args = [
            "--emit",
            "stdout",
            "--edition",
            edition(path, manifests),
            "--config",
            f"tab_spaces={width},hard_tabs={str(not spaces).lower()}",
        ]
        return await run_filter(binary, args, source, True)
    if server != "basedpyright":
        raise NavigationError("Formateur inconnu.")
    args = [
        "format",
        "--isolated",
        "--no-cache",
        "--config",
        f"indent-width={width}",
        "--config",
        'format.indent-style="space"' if spaces else 'format.indent-style="tab"',
        "--stdin-filename",
        "draft.pyi" if path.endswith(".pyi") else "draft.py",
    ]
    lines = source.split("\n")

    def coordinate(point):
        row, column = point["line"], point["character"]
        prefix = lines[row].encode()[: byte_index(lines[row], column)].decode()
        return f"{row + 1}:{len(prefix) + 1}"

    if not ranges:
        return await run_filter(tools / "bin/ruff", args + ["-"], source, False)
    # Ruff accepts one range. Format each against the original snapshot, then
    # merge non-overlapping replacements even when a statement spans several lines.
    changes = []
    for span in ranges:
        interval = coordinate(span["start"]) + "-" + coordinate(span["end"])
        result = await run_filter(
            tools / "bin/ruff", args + ["--range", interval, "-"], source, False
        )
        if result == source:
            continue
        left = 0
        while left < min(len(source), len(result)) and source[left] == result[left]:
            left += 1
        tail = 0
        while (
            tail < min(len(source), len(result)) - left
            and source[-1 - tail] == result[-1 - tail]
        ):
            tail += 1
        start = to_position(source, len(source[:left].encode()))
        end = to_position(source, len(source[: len(source) - tail].encode()))
        changes.append(
            {
                "range": {"start": start, "end": end},
                "newText": result[left : len(result) - tail],
            }
        )
    return apply_edits(source, changes)


def report(server, source, formatted):
    if (
        (not formatted.strip() and source.strip())
        or "\0" in formatted
        or "\r" in formatted
    ):
        raise NavigationError("Résultat de formatage invalide.")
    return {
        "server": server,
        "hits": [],
        "description": "",
        "partial": False,
        "formatted": {
            "hash": list(hashlib.sha256(source.encode()).digest()),
            "text": formatted,
        },
    }
