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
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

SERVERS = Path.home() / "Library/Application Support/Zed/languages"
LANGUAGES = {
    ".py": "python", ".pyi": "python",
    ".ts": "typescript", ".tsx": "typescriptreact", ".mts": "typescript", ".cts": "typescript",
    ".js": "javascript", ".jsx": "javascriptreact", ".mjs": "javascript", ".cjs": "javascript",
}
METHODS = {"definition", "references", "typeDefinition", "implementation", "hover", "rename"}
MAX_FRAME = 4 * 1024 * 1024


class NavigationError(Exception):
    pass


def family(path):
    language = LANGUAGES.get(Path(path).suffix)
    if language:
        return "basedpyright" if language == "python" else "vtsls"


def command(server):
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

    async def request(self, method, params):
        self.number += 1
        await self.send(id=self.number, method=method, params=params)
        while True:
            message = await self.receive()
            if "id" not in message:
                continue
            if "method" not in message:
                if message["id"] != self.number:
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
                          "window/workDoneProgress/create", "window/showMessageRequest"):
                result = None
            else:
                await self.send(id=message["id"], error={"code": -32601, "message": "Unsupported"})
                continue
            await self.send(id=message["id"], result=result)


@asynccontextmanager
async def connect(root, server):
    process = await asyncio.create_subprocess_exec(
        *command(server), cwd=root, start_new_session=True,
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
            "capabilities": {
                "general": {"positionEncodings": ["utf-16"]},
                "textDocument": {
                    "rename": {"prepareSupport": True},
                    "definition": {"linkSupport": True},
                    "typeDefinition": {"linkSupport": True},
                    "implementation": {"linkSupport": True},
                    "hover": {"contentFormat": ["plaintext", "markdown"]},
                },
            },
        })
        if result["capabilities"].get("positionEncoding", "utf-16") != "utf-16":
            raise NavigationError("Encodage de positions non pris en charge.")
        await rpc.send(method="initialized", params={})
        if server == "vtsls":
            await rpc.send(method="workspace/didChangeConfiguration",
                           params={"settings": {"typescript": {
                               "disableAutomaticTypeAcquisition": True, "tsserver": {"useSyntaxServer": "never"},
                           }}})
        else:
            await rpc.send(method="workspace/didChangeConfiguration",
                           params={"settings": {"basedpyright": {"analysis": {"diagnosticMode": "workspace"}}}})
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


def navigation_results(root, sources, locations, server):
    if not isinstance(locations, list):
        locations = [locations] if locations else []
    hits = []
    cached = {}
    seen = set()
    partial = False
    for target in locations:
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
        if (name, start, end) in seen:
            continue
        if len(hits) >= 300:
            partial = True
            break
        seen.add((name, start, end))
        row = span["start"]["line"]
        hit = dict(path=name, start=start, end=end, line=row + 1,
                   preview=lines[row].strip()[:240], hash=digest)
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


async def query(root, sources, path, offset, method, change=None):
    server = family(path)
    if method not in METHODS or not server or path not in sources:
        raise NavigationError("Cette requête ne correspond pas au projet.")
    root = root.resolve()
    for name, text in sources.items():
        dest = root / name
        if Path(name).is_absolute() or ".." in Path(name).parts or family(name) != server:
            raise NavigationError("Chemin de document invalide.")
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("x", encoding="utf-8") as file:
            file.write(text)
    if server == "vtsls":
        (root / "tsconfig.json").write_text(json.dumps({
            "compilerOptions": {"allowJs": True, "checkJs": True, "noEmit": True,
                                "module": "esnext", "moduleResolution": "bundler", "jsx": "preserve"},
            "typeAcquisition": {"enable": False},
        }))
    uri = (root / path).as_uri()
    params = {"textDocument": {"uri": uri}, "position": to_position(sources[path], offset)}
    if method == "references":
        params["context"] = {"includeDeclaration": True}
    async with connect(root, server) as rpc:
        await rpc.send(method="textDocument/didOpen", params={"textDocument": {
            "uri": uri, "languageId": LANGUAGES[Path(path).suffix], "version": 1, "text": sources[path],
        }})
        if server == "basedpyright" and method in ("references", "rename"):
            for name, text in sources.items():
                if name != path:
                    await rpc.send(method="textDocument/didOpen", params={"textDocument": {
                        "uri": (root / name).as_uri(), "languageId": "python", "version": 1, "text": text,
                    }})
        if method == "rename":
            return await rename(rpc, params, root, sources, server, path, offset, change)
        response = await rpc.request("textDocument/" + method, params)
    if method == "hover":
        contents = (response or {}).get("contents", [])
        items = contents if isinstance(contents, list) else [contents]
        description = "\n".join(item if isinstance(item, str) else item["value"] for item in items)
        return dict(server=server, hits=[], description=description[:16384], partial=len(description) > 16384)
    return navigation_results(root, sources, response, server)



async def navigate(request, load_sources):
    path = request["path"]
    method = request["method"]
    buffers = request["buffers"]
    if (not isinstance(path, str) or not family(path) or not isinstance(method, str) or method not in METHODS
            or not isinstance(buffers, dict) or path not in buffers
            or any(not isinstance(text, str) for text in buffers.values())):
        raise NavigationError("Demande de navigation invalide.")
    sources = await asyncio.to_thread(load_sources, family(path), buffers)
    with TemporaryDirectory(prefix="zed-lsp-") as directory:
        return await query(Path(directory), sources, path, request["offset"], method, request.get("change"))


async def serve(process, lock, load_sources):
    if process.command:
        process.exit(1)
        return
    try:
        async with asyncio.timeout(16):
            size = int.from_bytes(await process.stdin.readexactly(4), "big")
            if not 0 < size <= MAX_FRAME:
                raise NavigationError("Brouillons trop volumineux.")
            request = json.loads(await process.stdin.readexactly(size))
            if lock.locked():
                raise NavigationError("Analyse déjà en cours sur le Mac. Réessayez dans quelques secondes.")
            async with lock:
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
