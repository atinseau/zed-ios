"""Read-only navigation through Zed's installed language servers."""
import asyncio
from contextlib import asynccontextmanager
import hashlib
import json
import keyword
import os
from pathlib import Path
import shutil
import signal
import tomllib
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

SERVERS = Path.home() / "Library/Application Support/Zed/languages"
LANGUAGES = {
    ".rs": "rust",
    ".py": "python", ".pyi": "python",
    ".ts": "typescript", ".tsx": "typescriptreact", ".mts": "typescript", ".cts": "typescript",
    ".js": "javascript", ".jsx": "javascriptreact", ".mjs": "javascript", ".cjs": "javascript",
}
CALL_METHODS = {"incomingCalls", "outgoingCalls"}
METHODS = CALL_METHODS | {"definition", "references", "typeDefinition", "implementation", "hover", "rename", "diagnostics", "completion", "signatureHelp", "codeAction", "inlayHint", "formatting", "rangeFormatting"}
MAX_FRAME = 4 * 1024 * 1024


class NavigationError(Exception):
    pass


def family(path):
    language = LANGUAGES.get(Path(path).suffix)
    if language == "rust":
        return "rust-analyzer"
    if language:
        return "basedpyright" if language == "python" else "vtsls"


# Rust sources may refer to other files. Only expose the staged tree, and
# never grant the analyzer permission to start Cargo, rustc or a macro server.
RUST_PROFILE = """(version 1)
(deny default)
(import "dyld-support.sb")
(allow process-exec* (literal (param "BIN")))
(allow sysctl-read file-read-metadata)
(allow file-read* (literal (param "BIN")) (subpath "/System") (subpath "/usr/lib")
       (literal "/dev/null") (literal "/dev/urandom") (subpath (param "ROOT")))
(allow file-write* (subpath (param "ROOT")) (literal "/dev/null"))
"""


def rust_project(sources, active, manifests):
    # Generate the module roots ourselves. Never use a supplied rust-project.json
    # or ask Cargo for metadata on an untrusted checkout.
    roots = {}
    libraries = {}
    for folder, text in manifests.items():
        try:
            manifest = tomllib.loads(text)
        except (ValueError, RecursionError):
            continue
        package = manifest.get("package")
        library = manifest.get("lib", {})
        if not isinstance(package, dict) or not isinstance(library, dict):
            continue
        edition = package.get("edition")
        if edition not in ("2015", "2018", "2021", "2024"):
            edition = "2024"
        name = library.get("name", package.get("name"))
        if not isinstance(name, str) or not name.replace("-", "_").isidentifier():
            continue
        lib = library.get("path", "src/lib.rs")
        if isinstance(lib, str) and (folder / lib).as_posix() in sources:
            root = folder / lib
            libraries[folder] = root
            roots[root] = (name.replace("-", "_"), edition, None)
        bins = manifest.get("bin", [])
        if isinstance(bins, list):
            for entry in [*bins, {"path": "src/main.rs"}]:
                path = entry.get("path") if isinstance(entry, dict) else None
                if isinstance(path, str) and (folder / path).as_posix() in sources:
                    roots.setdefault(folder / path, (None, edition, folder))
    for name in sources:
        path = Path(name)
        if path.name in ("lib.rs", "main.rs") or path.parent.name in ("bin", "examples", "tests"):
            roots.setdefault(path, (None, "2024", None))
    path = Path(active)
    if not any(path.is_relative_to(root.parent) for root in roots):
        roots[path] = (None, "2024", None)
    crates = []
    indices = {root: i for i, root in enumerate(sorted(roots))}
    for root, index in indices.items():
        name, edition, package = roots[root]
        library = libraries.get(package)
        deps = []
        if library and library != root:
            deps.append({"crate": indices[library], "name": roots[library][0]})
        crates.append(dict(display_name=name or f"duo_{index}", root_module=root.as_posix(),
                           edition=edition, deps=deps, cfg=[], env={}, is_workspace_member=True))
    return {"crates": crates}


def command(server, root):
    if server == "rust-analyzer":
        folder = SERVERS / server
        binary = next((p for p in sorted(folder.glob("rust-analyzer-????-??-??"), reverse=True)
                       if not p.is_symlink() and p.is_file() and os.access(p, os.X_OK)), None)
        if binary is None:
            raise NavigationError("Installez rust-analyzer dans Zed sur le Mac.")
        return ["/usr/bin/sandbox-exec", "-D", f"ROOT={root}", "-D", f"BIN={binary}",
                "-p", RUST_PROFILE, str(binary)]
    node = shutil.which("node")
    package = SERVERS / server / "node_modules"
    script = package / ("basedpyright/langserver.index.js" if server == "basedpyright"
                        else "@vtsls/language-server/bin/vtsls.js")
    if not node or not script.is_file():
        raise NavigationError(f"Installez Node et {server} dans Zed sur le Mac.")
    return [node, str(script), "--stdio"]


class Connection:
    def __init__(self, process, root):
        self.process = process
        self.root = root
        self.number = 0
        self.ready = False

    async def send(self, **payload):
        data = json.dumps(dict(jsonrpc="2.0", **payload), ensure_ascii=False).encode()
        self.process.stdin.write(f"Content-Length: {len(data)}\r\n\r\n".encode() + data)
        await self.process.stdin.drain()

    async def receive(self):
        headers = await self.process.stdout.readuntil(b"\r\n\r\n")
        fields = dict(line.split(b":", 1) for line in headers[:-4].lower().split(b"\r\n"))
        length = int(fields[b"content-length"])
        if not 0 < length <= MAX_FRAME:
            raise NavigationError("Réponse du serveur de langage trop longue.")
        return json.loads(await self.process.stdout.readexactly(length))

    async def dispatch(self, *, indexing=False, diagnostics_uri=None):
        while not (indexing and self.ready):
            message = await self.receive()
            if diagnostics_uri and message.get("method") == "textDocument/publishDiagnostics":
                published = message["params"]
                if published["uri"] == diagnostics_uri and published.get("version") in (None, 1):
                    return published["diagnostics"]
                continue
            if message.get("method") == "experimental/serverStatus":
                status = message["params"]
                if status.get("health") == "error":
                    raise NavigationError("rust-analyzer ne peut pas indexer ces modules.")
                self.ready = status.get("quiescent") is True
                continue
            if "id" not in message:
                continue
            if "method" not in message:
                if indexing or diagnostics_uri or message["id"] != self.number:
                    raise NavigationError("Réponse inattendue du serveur de langage.")
                if "error" in message:
                    raise NavigationError("Cette opération a échoué sur le serveur de langage.")
                return message.get("result")
            # Servers may request configuration, registration or UI while indexing.
            name = message["method"]
            if name == "workspace/configuration":
                result = [{} for _ in message["params"]["items"]]
            elif name == "workspace/workspaceFolders":
                result = [{"uri": self.root.as_uri(), "name": "Duo"}]
            elif name in ("client/registerCapability", "client/unregisterCapability",
                          "window/workDoneProgress/create", "window/showMessageRequest",
                          "workspace/diagnostic/refresh"):
                result = None
            else:
                await self.send(id=message["id"], error={"code": -32601, "message": "Unsupported"})
                continue
            await self.send(id=message["id"], result=result)

    async def request(self, method, params):
        self.number += 1
        await self.send(id=self.number, method=method, params=params)
        return await self.dispatch()


@asynccontextmanager
async def connect(root, server):
    process = await asyncio.create_subprocess_exec(
        *command(server, root), cwd=root, start_new_session=True,
        env={"HOME": str(root), "TMPDIR": str(root), "PATH": "/usr/bin:/bin",
             "LANG": "en_US.UTF-8", "NO_COLOR": "1"},
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,
    )
    try:
        rpc = Connection(process, root)
        result = await rpc.request("initialize", {
            "processId": None, "rootUri": root.as_uri(),
            "workspaceFolders": [{"uri": root.as_uri(), "name": "Duo"}],
            **({"initializationOptions": {
                "cargo": {"buildScripts": {"enable": False}},
                "procMacro": {"enable": False}, "checkOnSave": False,
                "completion": {"autoimport": {"enable": False}},
            }} if server == "rust-analyzer" else {}),
            "capabilities": {
                "experimental": {"serverStatusNotification": server == "rust-analyzer"},
                "general": {"positionEncodings": ["utf-16"]},
                "workspace": {"diagnostics": {"refreshSupport": True}},
                "textDocument": {
                    "inlayHint": {"resolveSupport": {"properties": ["textEdits"]}},
                    "codeAction": {
                        "codeActionLiteralSupport": {"codeActionKind": {"valueSet": ["", "quickfix", "refactor", "source"]}},
                        "dataSupport": True, "resolveSupport": {"properties": ["edit"]},
                    },
                    "signatureHelp": {"signatureInformation": {
                        "documentationFormat": ["plaintext"],
                        "parameterInformation": {"labelOffsetSupport": True},
                        "activeParameterSupport": True,
                    }},
                    "diagnostic": {"relatedDocumentSupport": False},
                    "publishDiagnostics": {"versionSupport": True},
                    "completion": {"completionItem": {"snippetSupport": True,
                        "insertReplaceSupport": True, "documentationFormat": ["plaintext"]}},
                    "rename": {"prepareSupport": True},
                    "callHierarchy": {"dynamicRegistration": False},
                    "definition": {"linkSupport": True},
                    "typeDefinition": {"linkSupport": True},
                    "implementation": {"linkSupport": True},
                    "hover": {"contentFormat": ["plaintext", "markdown"]},
                },
            },
        })
        rpc.capabilities = result["capabilities"]
        if result["capabilities"].get("positionEncoding", "utf-16") != "utf-16":
            raise NavigationError("Encodage de positions non pris en charge.")
        await rpc.send(method="initialized", params={})
        if server == "vtsls":
            hints = {
                "parameterNames": {"enabled": "all", "suppressWhenArgumentMatchesName": False},
                "variableTypes": {"enabled": True, "suppressWhenTypeMatchesName": False},
                "parameterTypes": {"enabled": True}, "propertyDeclarationTypes": {"enabled": True},
                "functionLikeReturnTypes": {"enabled": True}, "enumMemberValues": {"enabled": True},
            }
            await rpc.send(method="workspace/didChangeConfiguration",
                           params={"settings": {"javascript": {"suggest": {"autoImports": False}, "inlayHints": hints},
                               "typescript": {"suggest": {"autoImports": False}, "inlayHints": hints,
                               "disableAutomaticTypeAcquisition": True, "tsserver": {"useSyntaxServer": "never"},
                           }}})
        elif server == "basedpyright":
            await rpc.send(method="workspace/didChangeConfiguration",
                           params={"settings": {"basedpyright": {"analysis": {"diagnosticMode": "workspace", "autoImportCompletions": False}}}})
        yield rpc
    finally:
        # vtsls also owns tsserver children. Stop the whole isolated group on cancellation.
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        await process.communicate()


def to_position(text, offset):
    raw = text.encode("utf-8")
    if type(offset) is not int or not 0 <= offset <= len(raw):
        raise NavigationError("Curseur hors du fichier.")
    prefix = raw[:offset].decode("utf-8")
    return {"line": prefix.count("\n"),
            "character": len(prefix.rsplit("\n", 1)[-1].encode("utf-16-le")) // 2}


def byte_index(line, character):
    encoded = line.encode("utf-16-le")
    if type(character) is not int or not 0 <= character * 2 <= len(encoded):
        raise NavigationError("Colonne LSP invalide.")
    return len(encoded[:character * 2].decode("utf-16-le").encode())


def navigation_results(root, sources, locations, server, *, indexed=False):
    if not isinstance(locations, list):
        locations = [locations] if locations else []
    hits = []
    cached = {}
    seen = set()
    partial = False
    for source_index, target in enumerate(locations):
        uri = urlsplit(target.get("uri") or target["targetUri"])
        path = Path(unquote(uri.path))
        if uri.scheme != "file" or uri.netloc or not path.is_relative_to(root):
            partial = True
            continue
        name = path.relative_to(root).as_posix()
        if name not in sources:
            partial = True
            continue
        if name not in cached:
            text = sources[name]
            lines = text.split("\n")
            starts = [0]
            for line in lines[:-1]:
                starts.append(starts[-1] + len(line.encode()) + 1)
            cached[name] = (lines, starts, list(hashlib.sha256(text.encode()).digest()))
        lines, starts, digest = cached[name]
        span = target.get("targetSelectionRange") or target["range"]
        positions = []
        for point in (span["start"], span["end"]):
            line = point["line"]
            if type(line) is not int or not 0 <= line < len(lines):
                raise NavigationError("Ligne LSP invalide.")
            positions.append(starts[line] + byte_index(lines[line], point["character"]))
        start, end = positions
        if end < start:
            raise NavigationError("Plage LSP invalide.")
        # Distinct diagnostic codes can apply to the exact same span.
        diagnostic = target.get("diagnostic")
        key = (name, start, end, diagnostic and (diagnostic["code"], diagnostic["message"], diagnostic["severity"]))
        if key in seen and not indexed:
            continue
        if len(hits) >= (301 if indexed else 300):
            partial = True
            break
        seen.add(key)
        row = span["start"]["line"]
        hit = dict(path=name, start=start, end=end, line=row + 1,
                   preview=lines[row].strip()[:240], hash=digest)
        if indexed:
            hit["source_index"] = source_index
        if diagnostic:
            hit["diagnostic"] = diagnostic
        if "replacement" in target:
            replacement = target["replacement"]
            if (span["end"]["line"] != row or start == end or not replacement.isprintable()
                    or len(replacement.encode()) > 1024 or end - start > 1024):
                raise NavigationError("Cette modification ne peut pas être prévisualisée.")
            line = lines[row].encode()
            left, right = start - starts[row], end - starts[row]
            hit["edit"] = dict(before=line[left:right].decode(), after=replacement,
                               prefix=line[:left].decode()[-50:], suffix=line[right:].decode()[:50])
        hits.append(hit)
    hits.sort(key=lambda hit: (hit["path"], hit["start"]))
    return dict(server=server, hits=hits, partial=partial, description="")


def validate_name(server, name):
    if not isinstance(name, str) or not name or len(name.encode()) > 256:
        raise NavigationError("Nom vide ou trop long.")
    if server == "basedpyright":
        valid = name.isidentifier() and not keyword.iskeyword(name)
    elif server == "rust-analyzer":
        reserved = set("""
            _ as async await break const continue crate dyn else enum extern false fn for if
            impl in let loop match mod move mut pub ref return self Self static struct super
            trait true type unsafe use where while abstract become box do final gen macro
            override priv try typeof unsized virtual yield
        """.split())
        valid = name.isidentifier() and name not in reserved
    else:
        reserved = {
            "break", "case", "catch", "class", "const", "continue", "debugger", "default",
            "delete", "do", "else", "enum", "export", "extends", "false", "finally", "for",
            "function", "if", "import", "in", "instanceof", "new", "null", "return", "super",
            "switch", "this", "throw", "true", "try", "typeof", "var", "void", "while", "with",
        }
        valid = name.replace("$", "_").isidentifier() and name not in reserved
    if not valid:
        raise NavigationError("Identifiant non valide pour ce langage.")


def rename_results(root, sources, response, server):
    if not isinstance(response, dict) or ("changes" in response) == ("documentChanges" in response):
        raise NavigationError("Le serveur ne propose aucun renommage compatible.")
    if "changes" in response:
        groups = response["changes"].items()
    else:
        groups = []
        for group in response["documentChanges"]:
            document = group.get("textDocument")
            if not document or "kind" in group or document.get("version") not in (None, 1):
                raise NavigationError("Renommage de fichier ou version incompatible.")
            groups.append((document["uri"], group["edits"]))
    locations = []
    for uri, edits in groups:
        for edit in edits:
            if "annotationId" in edit or not isinstance(edit.get("newText"), str):
                raise NavigationError("Modification LSP non prise en charge.")
            locations.append({"uri": uri, "range": edit["range"], "replacement": edit["newText"]})
    if not locations or len(locations) > 300:
        raise NavigationError("Le renommage doit concerner entre 1 et 300 occurrences.")
    result = navigation_results(root, sources, locations, server)
    hits = result["hits"]
    if result["partial"] or len(hits) != len(locations):
        raise NavigationError("Renommage incomplet ou hors projet. Aucune modification.")
    previous = None
    for hit in hits:
        if previous and hit["path"] == previous["path"] and hit["start"] < previous["end"]:
            raise NavigationError("Les modifications du serveur se chevauchent.")
        previous = hit
    return result


async def rename(rpc, params, root, sources, server, path, offset, change):
    prepared = await rpc.request("textDocument/prepareRename", params)
    if not prepared or prepared.get("defaultBehavior"):
        raise NavigationError("Placez le curseur sur un symbole pouvant être renommé.")
    target = {"uri": params["textDocument"]["uri"], "range": prepared.get("range", prepared)}
    result = navigation_results(root, sources, [target], server)
    hit, = result["hits"]
    if not hit["start"] <= offset <= hit["end"] or hit["start"] == hit["end"]:
        raise NavigationError("Sélection non valide.")
    old = sources[path].encode()[hit["start"]:hit["end"]].decode()
    if len(old.encode()) > 256 or not old.isprintable():
        raise NavigationError("Ce symbole ne peut pas être renommé.")
    if change is None:
        result["description"] = old
        return result
    name = change["new"]
    validate_name(server, name)
    if change["old"] != old or name == old:
        raise NavigationError("Symbole modifié ou nom identique.")
    response = await rpc.request("textDocument/rename", dict(params, newName=name))
    return rename_results(root, sources, response, server)


async def typescript_diagnostics(rpc, file):
    # vtsls first publishes an empty list while semantic checks are still running.
    # Ask its TypeScript service for the completed passes, with fixed commands.
    def position(location):
        return {"line": location["line"] - 1, "character": location["offset"] - 1}

    items = []
    for command in ("syntacticDiagnosticsSync", "semanticDiagnosticsSync", "suggestionDiagnosticsSync"):
        result = await rpc.request("workspace/executeCommand", {
            "command": "typescript.tsserverRequest",
            "arguments": [command, {"file": str(file), "includeLinePosition": True}],
        })
        if not result or result.get("command") != command or not result.get("success"):
            raise NavigationError("Diagnostic TypeScript incomplet.")
        for item in result["body"]:
            items.append({
                "range": {"start": position(item["startLocation"]), "end": position(item["endLocation"])},
                "code": item["code"], "source": "ts", "message": item["message"],
                "tags": [1] if item.get("reportsUnnecessary") else [],
                "severity": {"error": 1, "warning": 2, "message": 3, "suggestion": 4}[item["category"]],
            })
    return items


async def document_diagnostics(rpc, root, server, path, uri):
    if server == "basedpyright":
        items = await rpc.dispatch(diagnostics_uri=uri)
    elif server == "rust-analyzer":
        response = await rpc.request("textDocument/diagnostic", {
            "textDocument": {"uri": uri}, "identifier": "rust-analyzer",
        })
        if response.get("kind") != "full":
            raise NavigationError("Diagnostic Rust incomplet.")
        items = response["items"]
    else:
        items = await typescript_diagnostics(rpc, root / path)
    return items


def text_fix(action, server, uri, source):
    """Extract one complete, unambiguous draft-only edit. Never execute commands."""
    if action.get("disabled") is not None or not action.get("edit"):
        return None
    title = action["title"]
    if not isinstance(title, str) or not title.strip() or len(title) > 256 or not title.isprintable():
        return None
    command = action.get("command")
    if command is not None:
        # vtsls attaches a follow-up command even to complete quickfix edits.
        # Exclude package installs, file creation and any delegated commands.
        if (server != "vtsls" or action.get("kind") != "quickfix"
                or not isinstance(command, dict) or command.get("command") != "_typescript.applyCodeActionCommand"):
            return None
        fix, _, target = command["arguments"]
        if (target != uri or fix.get("commands") or not fix.get("changes")
                or any(c.get("isNewFile") or Path(c["fileName"]).as_uri() != uri for c in fix["changes"])):
            return None
    edit = action["edit"]
    if set(edit) == {"changes"} and set(edit["changes"]) == {uri}:
        changes = edit["changes"][uri]
    elif set(edit) == {"documentChanges"}:
        group, = edit["documentChanges"]
        if (set(group) != {"textDocument", "edits"} or group["textDocument"]["uri"] != uri
                or group["textDocument"].get("version") not in (1, None)):
            return None
        changes = group["edits"]
    else:
        return None
    if not 1 <= len(changes) <= 100:
        return None
    lines = source.split("\n")
    starts = [0]
    for line in lines[:-1]:
        starts.append(starts[-1] + len(line.encode()) + 1)

    def index(point):
        row = point["line"]
        if type(row) is not int or not 0 <= row < len(lines):
            raise NavigationError("Ligne LSP invalide.")
        return starts[row] + byte_index(lines[row], point["character"])

    edits = []
    raw = source.encode()
    for change in changes:
        if set(change) != {"range", "newText"}:
            return None
        start = index(change["range"]["start"])
        end = index(change["range"]["end"])
        text = change["newText"].replace("\r\n", "\n")
        if (end < start or max(end-start, len(text.encode())) > 65536
                or text.encode() == raw[start:end] or "\0" in text or "\r" in text):
            return None
        edits.append(dict(start=start, end=end, text=text))
    edits.sort(key=lambda e: e["start"])
    for previous, current in zip(edits, edits[1:]):
        if previous["end"] > current["start"] or previous["start"] == current["start"]:
            return None
    return dict(title=title, edits=edits)


async def code_actions(rpc, root, sources, server, path, uri, offset):
    source = sources[path]
    pos = to_position(source, offset)
    diagnostics = await document_diagnostics(rpc, root, server, path, uri)

    def coord(point):
        return point["line"], point["character"]

    matching = [d for d in diagnostics if coord(d["range"]["start"]) <= coord(pos) <= coord(d["range"]["end"])]
    actions = await rpc.request("textDocument/codeAction", {
        "textDocument": {"uri": uri}, "range": {"start": pos, "end": pos},
        "context": {"diagnostics": matching, "triggerKind": 1},
    }) or []
    fixes = []
    partial = len(actions) > 40
    for action in actions[:40]:
        try:
            if action.get("data") is not None and not action.get("edit") and not action.get("disabled"):
                action = await rpc.request("codeAction/resolve", action)
            fix = text_fix(action, server, uri, source)
        except (NavigationError, ValueError, TypeError, AttributeError, KeyError):
            fix = None
        if fix is None:
            partial = True
        elif fix not in fixes:
            fixes.append(fix)
    return dict(server=server, hits=[], description="", partial=partial, fixes=fixes)


async def diagnostics(rpc, root, sources, server, path, uri):
    items = await document_diagnostics(rpc, root, server, path, uri)
    return diagnostic_results(root, sources, server, uri, items)


def diagnostic_results(root, sources, server, uri, items, *, project=False):
    locations = []
    for item in items:
        severity = item.get("severity", 1)
        message = item["message"]
        if not isinstance(message, str) or not message.strip() or severity not in (1, 2, 3, 4):
            raise NavigationError("Diagnostic invalide.")
        if project and severity > 2:
            continue
        locations.append({
            "uri": uri, "range": item["range"],
            "diagnostic": {"message": message[:2048], "severity": severity,
                           "source": str(item.get("source") or server)[:64],
                           "unnecessary": 1 in (item.get("tags") or []),
                           "code": str(item.get("code", ""))[:128]},
        })
    # Keep errors visible above suggestions, including when truncating large lists.
    locations.sort(key=lambda hit: hit["diagnostic"]["severity"])
    result = navigation_results(root, sources, locations, server)
    result["hits"].sort(key=lambda hit: hit["diagnostic"]["severity"])
    return result


def completion_results(response, text, offset, position, server):
    if not isinstance(response, dict):
        response = {"items": response or []}
    items = response["items"]
    incomplete = bool(response.get("isIncomplete"))
    line = text.split("\n")[position["line"]]
    raw = text.encode()
    line_start = raw.rfind(b"\n", 0, offset) + 1
    column = offset - line_start
    prefix = line.encode()[:column].decode()
    i = len(prefix)
    while i and (prefix[i - 1].isalnum() or prefix[i - 1] in "_$"):
        i -= 1
    prefix = prefix[i:].casefold()
    encoded = line.encode("utf-16-le")
    offsets = {position["character"]: offset}

    def index(point):
        char = point["character"]
        if point["line"] != position["line"] or type(char) is not int or not 0 <= char * 2 <= len(encoded):
            raise NavigationError("Position de complétion invalide.")
        if char not in offsets:
            offsets[char] = line_start + len(encoded[:char * 2].decode("utf-16-le").encode())
        return offsets[char]

    def rank(item):
        label = (item.get("filterText") or item["label"]).casefold()
        return (not label.startswith(prefix), not item.get("preselect"), item.get("sortText") or label)

    suggestions = []
    size = 0
    for item in sorted(items, key=rank):
        if len(suggestions) >= 300:
            incomplete = True
            break
        # The paired service returns one replacement in the current document.
        # Do not expose server commands, cached data, URIs or additional edits.
        command = item.get("command") or {}
        if item.get("additionalTextEdits") or (command and command.get("command") != "_vtsls.completionCacheCommand"):
            continue
        label = item["label"]
        if not label or len(label.encode()) > 512 or "\n" in label:
            continue
        safe = {k: item[k] for k in ("label", "kind", "sortText", "filterText", "insertTextFormat",
                                     "insertTextMode", "preselect") if k in item}
        if item.get("detail"):
            safe["detail"] = item["detail"].split("\n", 1)[0][:256]
        edit = item.get("textEdit")
        if edit:
            replace = edit.get("range") or edit["replace"]
            insert = edit.get("insert")
            start, end = index(replace["start"]), index(replace["end"])
            if not start <= offset <= end or end - start > 4096:
                continue
            if insert and (index(insert["start"]) != start or index(insert["end"]) != offset):
                continue
            span = {"start": start, "end": end, "insert": bool(insert)}
            new = edit["newText"]
        else:
            span = None
            new = item.get("insertText") or label
        if not new or len(new.encode()) > 8192 or "\x00" in new:
            continue
        suggestion = {"item": safe, "span": span, "text": new.replace("\r\n", "\n").replace("\r", "\n")}
        size += len(json.dumps(suggestion, ensure_ascii=False).encode())
        if size > 1_900_000:
            incomplete = True
            break
        suggestions.append(suggestion)
    return dict(server=server, hits=[], description="", partial=incomplete, suggestions=suggestions)


def signature_results(response, server):
    """Keep offsets in UTF-16 for Zed. Forward text only, never interactive markup."""
    result = dict(server=server, hits=[], description="", partial=False)
    if response is None:
        return result
    signatures = response.get("signatures") if isinstance(response, dict) else None
    if not isinstance(signatures, list) or len(signatures) > 256:
        raise NavigationError("Liste de signatures invalide ou trop longue.")

    def index(item, key, size):
        value = item.get(key)
        if value is not None and (type(value) is not int or value < 0 or value >= size):
            return None
        return value

    def documentation(item):
        doc = item.get("documentation")
        if isinstance(doc, dict):
            doc = doc.get("value")
        if not isinstance(doc, str) or not doc.strip():
            return None
        if len(doc) > 16384:
            result["partial"] = True
            return doc[:16383] + "…"
        return doc

    cleaned = []
    for item in signatures:
        label = item.get("label") if isinstance(item, dict) else None
        if not isinstance(label, str) or not label or len(label) > 16384:
            raise NavigationError("Libellé de signature invalide.")
        units = len(label.encode("utf-16-le")) // 2
        parameters = item.get("parameters", [])
        if not isinstance(parameters, list) or len(parameters) > 256:
            raise NavigationError("Liste de paramètres invalide.")
        values = []
        for parameter in parameters:
            text = parameter.get("label") if isinstance(parameter, dict) else None
            if isinstance(text, list) and len(text) == 2 and all(type(v) is int for v in text):
                if not 0 <= text[0] < text[1] <= units:
                    raise NavigationError("Position de paramètre invalide.")
            elif not isinstance(text, str) or not text:
                raise NavigationError("Paramètre de signature invalide.")
            values.append(dict(label=text, documentation=documentation(parameter)))
        active = index(item, "activeParameter", len(values))
        if active is None:
            active = index(response, "activeParameter", len(values))
        cleaned.append(dict(label=label, documentation=documentation(item),
                            activeParameter=active, parameters=values))
    result["signatureHelp"] = dict(signatures=cleaned,
                                   activeSignature=index(response, "activeSignature", len(cleaned)))
    return result


def clean_hint(raw, lines):
    def position(point):
        row, column = point["line"], point["character"]
        if type(row) is not int or not 0 <= row < len(lines):
            raise NavigationError("Ligne d’indice invalide.")
        byte_index(lines[row], column)
        return {"line": row, "character": column}

    label = raw["label"]
    if isinstance(label, list):
        # Never pass commands, locations in the temporary tree or server data to iOS.
        if any(part.get("command") for part in label):
            return None
        label = "".join(part["value"] for part in label)
    if not isinstance(label, str) or not label.strip() or len(label.encode()) > 1024 or not label.isprintable():
        return None
    hint = dict(label=label, position=position(raw["position"]),
                paddingLeft=raw.get("paddingLeft") is True, paddingRight=raw.get("paddingRight") is True)
    if type(raw.get("kind")) is int and raw["kind"] in (1, 2):
        hint["kind"] = raw["kind"]
    changes = raw.get("textEdits") or []
    if len(changes) > 32:
        return None
    edits = []
    spans = []
    for change in changes:
        if set(change) != {"range", "newText"}:
            return None
        start = position(change["range"]["start"])
        end = position(change["range"]["end"])
        text = change["newText"].replace("\r\n", "\n")
        if "\0" in text or "\r" in text or len(text.encode()) > 8192:
            return None
        spans.append(((start["line"], start["character"]), (end["line"], end["character"])))
        edits.append({"range": {"start": start, "end": end}, "newText": text})
    if edits:
        spans.sort()
        if (any(start > end for start, end in spans)
                or any(a[1] > b[0] or a[0] == b[0] for a, b in zip(spans, spans[1:]))):
            return None
        hint["textEdits"] = edits
    return hint


async def inlay_hints(rpc, source, uri, server):
    lines = source.split("\n")
    items = await rpc.request("textDocument/inlayHint", {
        "textDocument": {"uri": uri},
        "range": {"start": {"line": 0, "character": 0}, "end": to_position(source, len(source.encode()))},
    }) or []
    hints = []
    partial = len(items) > 512
    remaining = 128
    for item in items[:512]:
        try:
            if item.get("data") is not None and not item.get("textEdits"):
                if remaining:
                    remaining -= 1
                    try:
                        resolved = await rpc.request("inlayHint/resolve", item)
                        if resolved and resolved.get("position") == item["position"] and resolved.get("label") == item["label"]:
                            item = resolved
                        else:
                            partial = True
                    except NavigationError:
                        partial = True
                else:
                    partial = True
            hint = clean_hint(item, lines)
        except (ValueError, KeyError, TypeError, AttributeError, NavigationError):
            hint = None
        if hint is None:
            partial = True
        elif hint not in hints:
            hints.append(hint)
    return dict(server=server, hints=hints, hits=[], description="", partial=partial)


def call_results(root, sources, server, origin, calls, incoming):
    # fromRanges refer to the caller, even for an outgoing edge. The next
    # level needs the callee's declaration, which can be in a different file.
    def declaration(item):
        span = item.get("selectionRange") or item["range"]
        return {"uri": item["uri"], "range": span}

    def label(item):
        return " ".join(item["name"].split())[:240]

    nodes = [declaration(origin)]
    sites = []
    edges = []
    for edge in calls[:300]:
        item = edge["from" if incoming else "to"]
        ranges = edge.get("fromRanges") or []
        if ranges:
            first = min(ranges, key=lambda span: (span["start"]["line"], span["start"]["character"]))
            site = {"uri": (item if incoming else origin)["uri"], "range": first}
        else:
            site = declaration(item)
        nodes.append(declaration(item))
        sites.append(site)
        edges.append((label(item), max(1, len(ranges))))

    def locations(items):
        # Keep server order indices through project filtering and sorting.
        return navigation_results(root, sources, items, server, indexed=True)

    positions = locations(nodes)
    by_id = {hit.pop("source_index"): hit for hit in positions["hits"]}
    if 0 not in by_id:
        raise NavigationError("Déclaration hors du projet.")
    report = locations(sites)
    report["partial"] |= positions["partial"] or len(calls) > 300
    report["description"] = label(origin)
    report["root"] = by_id[0]
    valid = []
    for hit in report["hits"]:
        index = hit.pop("source_index")
        node = by_id.get(index + 1)
        if node is None:
            report["partial"] = True
            continue
        name, count = edges[index]
        hit["call"] = dict(name=name, count=count, node=node)
        valid.append(hit)
    valid.sort(key=lambda hit: (hit["call"]["node"]["path"], hit["start"]))
    report["hits"] = valid
    return report


async def call_hierarchy(rpc, params, root, sources, server, method):
    if rpc.capabilities.get("callHierarchyProvider") in (None, False):
        raise NavigationError("Ce serveur ne propose pas la hiérarchie des appels.")
    roots = await rpc.request("textDocument/prepareCallHierarchy", params)
    if not roots:
        raise NavigationError("Placez le curseur sur une fonction ou une méthode.")
    item = roots[0]
    # The opaque data supplied by the language server stays in this session.
    calls = await rpc.request("callHierarchy/" + method, {"item": item})
    return call_results(root, sources, server, item, calls or [], method == "incomingCalls")


async def query(root, sources, path, offset, method, change=None, manifests=None, formatting=None, environment=None):
    server = family(path)
    if (method not in METHODS and method != "projectDiagnostics") or not server or path not in sources:
        raise NavigationError("Cette requête ne correspond pas au projet.")
    root = root.resolve()
    if method in ("formatting", "rangeFormatting"):
        import paired_format
        source = sources[path]
        options, ranges = paired_format.options_for(formatting, source, method == "rangeFormatting")
        if server != "vtsls":
            result = await paired_format.native_format(server, path, source, options, ranges, manifests or {})
            return paired_format.report(server, source, result)
    for name, text in sources.items():
        dest = root / name
        if Path(name).is_absolute() or ".." in Path(name).parts or family(name) != server:
            raise NavigationError("Chemin de document invalide.")
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("x", encoding="utf-8") as file:
            file.write(text)
    if environment is not None:
        version, files = environment
        def stage_dependencies():
            packages = root / ".duo-packages"
            packages.mkdir()
            for relative, data in files.items():
                dest = packages / relative
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
            (root / "pyrightconfig.json").write_text(json.dumps({
                "extraPaths": [packages.name], "pythonVersion": version,
                "exclude": [packages.name],
            }))
        await asyncio.to_thread(stage_dependencies)
    if server == "vtsls":
        (root / "tsconfig.json").write_text(json.dumps({
            "compilerOptions": {"allowJs": True, "checkJs": True, "noEmit": True,
                                "module": "esnext", "moduleResolution": "bundler", "jsx": "preserve"},
            "typeAcquisition": {"enable": False},
        }))
    elif server == "rust-analyzer":
        (root / "rust-project.json").write_text(json.dumps(rust_project(sources, path, manifests or {})))
    uri = (root / path).as_uri()
    params = {"textDocument": {"uri": uri}, "position": to_position(sources[path], offset)}
    if method == "completion":
        params["context"] = {"triggerKind": 1}
    if method == "references":
        params["context"] = {"includeDeclaration": True}
    if method == "projectDiagnostics" and server == "basedpyright":
        return await python_report(root, sources)
    async with connect(root, server) as rpc:
        if server == "rust-analyzer":
            # Opening an overlay before loading the crate can suppress native diagnostics.
            await rpc.dispatch(indexing=True)
        await rpc.send(method="textDocument/didOpen", params={"textDocument": {
            "uri": uri, "languageId": LANGUAGES[Path(path).suffix], "version": 1, "text": sources[path],
        }})
        if method in ("formatting", "rangeFormatting"):
            result = await paired_format.lsp_format(rpc, uri, source, options, ranges)
            return paired_format.report(server, source, result)
        if method == "projectDiagnostics":
            return await check_sources(rpc, root, server, sources, path)
        if method == "inlayHint":
            return await inlay_hints(rpc, sources[path], uri, server)
        if method == "codeAction":
            return await code_actions(rpc, root, sources, server, path, uri, offset)
        if method == "diagnostics":
            return await diagnostics(rpc, root, sources, server, path, uri)
        if server == "basedpyright" and (method in ("references", "rename") or method in CALL_METHODS):
            for name, text in sources.items():
                if name != path:
                    await rpc.send(method="textDocument/didOpen", params={"textDocument": {
                        "uri": (root / name).as_uri(), "languageId": "python", "version": 1, "text": text,
                    }})
        if method in CALL_METHODS:
            return await call_hierarchy(rpc, params, root, sources, server, method)
        if method == "rename":
            return await rename(rpc, params, root, sources, server, path, offset, change)
        response = await rpc.request("textDocument/" + method, params)
    if method == "completion":
        return completion_results(response, sources[path], offset, params["position"], server)
    if method == "signatureHelp":
        return signature_results(response, server)
    if method == "hover":
        contents = (response or {}).get("contents", [])
        items = contents if isinstance(contents, list) else [contents]
        description = "\n".join(item if isinstance(item, str) else item["value"] for item in items)
        return dict(server=server, hits=[], description=description[:16384], partial=len(description) > 16384)
    return navigation_results(root, sources, response, server)



def agent_excerpts(sources, hits):
    """Attach the span and up to two adjacent lines on either side, on request only."""
    by_path = {}
    for hit in hits:
        by_path.setdefault(hit["path"], []).append(hit)
    remaining = 512 * 1024
    for name, group in by_path.items():
        raw = sources[name].encode()
        for hit in group:
            # Offsets were already validated as UTF-8 by navigation_results.
            start, end = hit["start"], hit["end"]
            for _ in range(3):
                start = raw.rfind(b"\n", 0, start)
                if start < 0:
                    break
            start += 1
            for _ in range(3):
                end = raw.find(b"\n", end)
                if end < 0:
                    end = len(raw)
                    break
                end += 1
            else:
                end -= 1
            size = end - start
            if size > 32768 or size > remaining:
                continue
            remaining -= size
            hit["excerpt"] = {"first": max(1, hit["line"] - 2), "text": raw[start:end].decode()}


async def project_report(request, load_sources):
    """Check all eligible sources, including unopened files, using one session per server."""
    buffers = request["buffers"]
    if not isinstance(buffers, dict) or any(
        not family(name) or not isinstance(text, str) for name, text in buffers.items()
    ):
        raise NavigationError("Brouillons du projet invalides.")
    import paired_toolchains
    selection = request.get("toolchain")
    results, failures, checked = [], [], {}
    partial = False
    # Keep one analyzer active at a time, as with ordinary navigation requests.
    for server in ("basedpyright", "rust-analyzer", "vtsls"):
        drafts = {name: text for name, text in buffers.items() if family(name) == server}
        environment = None
        try:
            if server == "basedpyright" and selection is not None:
                sources, manifests, environment = await asyncio.to_thread(
                    load_sources, server, drafts, selection)
            else:
                sources, manifests = await asyncio.to_thread(load_sources, server, drafts)
            if not sources:
                continue
            path = min(sources)
            with TemporaryDirectory(prefix="zed-diagnostics-") as directory:
                async with asyncio.timeout(4.5):
                    report = await query(Path(directory), sources, path, 0, "projectDiagnostics",
                                         manifests=manifests, environment=environment)
            checked[server] = len(sources)
            partial |= report["partial"]
            if request.get("agent_excerpts") is True:
                agent_excerpts(sources, report["hits"])
            results.extend(report["hits"])
        except (NavigationError, paired_toolchains.Invalid) as error:
            failures.append(f"{server} · {error}")
        except TimeoutError:
            failures.append(f"{server} · Délai dépassé")
        except (OSError, ValueError, KeyError, TypeError, asyncio.IncompleteReadError,
                asyncio.LimitOverrunError):
            failures.append(f"{server} · Analyse impossible")
    if not checked and failures:
        raise NavigationError("\n".join(failures))
    results.sort(key=lambda hit: (hit["diagnostic"]["severity"], hit["path"], hit["start"]))
    hits, remaining = [], 1800 * 1024
    for hit in results:
        remaining -= len(json.dumps(hit, ensure_ascii=False).encode()) + 2
        if remaining < 0 or len(hits) >= 300:
            partial = True
            break
        hits.append(hit)
    return dict(server="project", hits=hits, description="\n".join(failures),
                checked=checked, partial=partial or bool(failures))


async def python_report(root, sources):
    # The language server can publish provisional empty results even at
    # version 1. Use the same installed analyzer's completed workspace pass.
    node = shutil.which("node")
    script = SERVERS / "basedpyright/node_modules/basedpyright/index.js"
    if not node or not script.is_file():
        raise NavigationError("Installez Node et basedpyright dans Zed sur le Mac.")
    process = await asyncio.create_subprocess_exec(
        node, str(script), "--outputjson", cwd=root, start_new_session=True,
        env={"HOME": str(root), "TMPDIR": str(root), "PATH": "/usr/bin:/bin",
             "LANG": "en_US.UTF-8", "NO_COLOR": "1"},
        stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,
    )
    try:
        data = bytearray()
        while chunk := await process.stdout.read(65536):
            data.extend(chunk)
            if len(data) > MAX_FRAME:
                raise NavigationError("Rapport Python trop long.")
        if await process.wait() not in (0, 1):
            raise NavigationError("Analyse Python interrompue.")
    finally:
        if process.returncode is None:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            await process.communicate()
    output = json.loads(data)
    if output["summary"]["filesAnalyzed"] != len(sources):
        raise NavigationError("Analyse Python incomplète.")
    items = {}
    for d in output["generalDiagnostics"]:
        if d["severity"] not in ("error", "warning"):
            continue
        path = Path(d["file"])
        if not path.is_relative_to(root) or path.relative_to(root).as_posix() not in sources:
            raise NavigationError("Diagnostic Python hors projet.")
        items.setdefault(path.as_uri(), []).append({
            "message": d["message"], "range": d["range"], "code": d.get("rule", ""),
            "severity": 1 if d["severity"] == "error" else 2,
        })
    hits, partial = [], False
    for uri, diagnostics in items.items():
        report = diagnostic_results(root, sources, "basedpyright", uri, diagnostics, project=True)
        hits.extend(report["hits"])
        partial |= report["partial"]
    return dict(hits=hits, partial=partial)


async def check_sources(rpc, root, server, sources, active):
    uris = {name: (root / name).as_uri() for name in sorted(sources)}
    for name, uri in uris.items():
        if name != active:
            await rpc.send(method="textDocument/didOpen", params={"textDocument": {
                "uri": uri, "languageId": LANGUAGES[Path(name).suffix],
                "version": 1, "text": sources[name],
            }})
    hits = []
    partial = False
    for name, uri in uris.items():
        items = await document_diagnostics(rpc, root, server, name, uri)
        report = diagnostic_results(root, sources, server, uri, items, project=True)
        hits.extend(report["hits"])
        partial |= report["partial"]
        if len(hits) > 300:
            hits.sort(key=lambda hit: hit["diagnostic"]["severity"])
            del hits[300:]
            partial = True
    return dict(hits=hits, partial=partial)


async def navigate(request, load_sources):
    if request["method"] == "projectDiagnostics":
        return await project_report(request, load_sources)
    path = request["path"]
    method = request["method"]
    buffers = request["buffers"]
    if (not isinstance(path, str) or not family(path) or not isinstance(method, str) or method not in METHODS
            or not isinstance(buffers, dict) or path not in buffers
            or any(not isinstance(text, str) for text in buffers.values())):
        raise NavigationError("Demande de navigation invalide.")
    selection = request.get("toolchain")
    environment = None
    if selection is None:
        sources, manifests = await asyncio.to_thread(load_sources, family(path), buffers)
    else:
        import paired_toolchains
        if family(path) != "basedpyright":
            raise NavigationError("Environnement Python incompatible.")
        try:
            sources, manifests, environment = await asyncio.to_thread(load_sources, family(path), buffers, selection)
        except paired_toolchains.Invalid as error:
            raise NavigationError(str(error)) from error
    offset = request["offset"]
    if method in CALL_METHODS and (node := request.get("call_root")) is not None:
        if not isinstance(node, dict) or not isinstance(node.get("path"), str):
            raise NavigationError("Déclaration invalide.")
        path = node["path"]
        if path not in sources or list(hashlib.sha256(sources[path].encode()).digest()) != node["hash"]:
            raise NavigationError("Déclaration périmée · Relancez la hiérarchie")
        offset = node["start"]
    with TemporaryDirectory(prefix="zed-lsp-") as directory:
        return await query(Path(directory), sources, path, offset, method,
                           request.get("change"), manifests, request.get("formatting"), environment)


class NavigationQueue:
    """One running analysis and one pending draft across all paired sessions."""

    def __init__(self):
        self.slots = asyncio.BoundedSemaphore(2)
        self.lock = asyncio.Lock()

    @asynccontextmanager
    async def turn(self):
        busy = "Analyse déjà en cours sur le Mac. Réessayez dans quelques secondes."
        if self.slots.locked():
            raise NavigationError(busy)
        async with self.slots:
            try:
                async with asyncio.timeout(3):
                    await self.lock.acquire()
            except TimeoutError as error:
                raise NavigationError(busy) from error
            try:
                yield
            finally:
                self.lock.release()


async def serve(process, queue, load_sources):
    if process.command:
        process.exit(1)
        return
    try:
        async with asyncio.timeout(16):
            size = int.from_bytes(await process.stdin.readexactly(4), "big")
            if not 0 < size <= MAX_FRAME:
                raise NavigationError("Brouillons trop volumineux.")
            request = json.loads(await process.stdin.readexactly(size))
            async with queue.turn():
                result = await navigate(request, load_sources)
            output = json.dumps({"Ok": result}, ensure_ascii=False).encode()
            if len(output) > 2 * 1024 * 1024:
                raise NavigationError("Trop de résultats.")
    except NavigationError as error:
        output = json.dumps({"Err": str(error)}).encode()
    except TimeoutError:
        output = json.dumps({"Err": "Délai du serveur de langage dépassé."}).encode()
    except (OSError, ValueError, KeyError, TypeError, asyncio.IncompleteReadError, asyncio.LimitOverrunError):
        output = json.dumps({"Err": "Analyse impossible. Vérifiez le projet et les outils du Mac."}).encode()
    process.stdout.write(len(output).to_bytes(4, "big") + output)
    process.exit(0)
