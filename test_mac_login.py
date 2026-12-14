import ctypes
import io
import json
import os
import plistlib
import stat
from contextlib import redirect_stderr
import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
import asyncssh
from mac_login import project_id, project_root, selected_device, start
from import_hosts import profiles, refresh

class Tests(unittest.IsolatedAsyncioTestCase):
    async def test_call_servers(self):
        import paired_lsp as lsp
        from test_call_hierarchy import FILES
        for path, target in [("test.py", "double"), ("lib.rs", "double"),
                             ("service.ts", "total"), ("service.js", "total")]:
            with self.subTest(path=path):
                text = FILES.get(path, "function total(n){return n;}\nfunction calcul(){return total(2);}\n")
                sources = {key: value for key, value in FILES.items() if lsp.family(key) == lsp.family(path)}
                sources[path] = text
                async def fetch(method, offset, node=None):
                    request = dict(path=path, buffers={path: text}, offset=offset,
                                   method=method, call_root=node)
                    return await lsp.navigate(request, lambda server, buffers: (sources, {}))
                offset = text.index(target) + 1
                result = await fetch("incomingCalls", offset)
                self.assertEqual(result["description"], target)
                first = result["hits"][0]
                caller = "facture" if path.endswith(".ts") else "calcul"
                self.assertEqual(first["call"]["name"], caller)
                node = first["call"]["node"]
                outgoing = await fetch("outgoingCalls", offset, node)
                self.assertEqual(outgoing["description"], caller)
                hit = outgoing["hits"][0]
                self.assertEqual(hit["call"]["node"]["path"], path)
                self.assertEqual(hit["path"], first["path"])
                self.assertEqual(hit["start"], first["start"])
                self.assertTrue(sources[hit["path"]].encode()[hit["start"]:].startswith(target.encode()))
                sources[node["path"]] += "\n"
                with self.assertRaisesRegex(lsp.NavigationError, "périmée"):
                    await fetch("incomingCalls", offset, node)

    def test_call_ranges_and_scope(self):
        import paired_lsp as lsp
        source = "a() 🧭 b() b()"
        def span(character):
            return dict(start=dict(line=0, character=character), end=dict(line=0, character=character+1))
        def node(name, uri, col):
            return dict(name=name, uri=uri, selectionRange=span(col))
        origin = node("a", (self.root / "a.ts").as_uri(), 0)
        child = node("b", (self.root / "b.ts").as_uri(), 0)
        outside = node("c", (self.root.parent / "other.ts").as_uri(), 0)
        def resolve(calls):
            return lsp.call_results(self.root, {"a.ts": source, "b.ts": "b()"}, "vtsls", origin, calls, False)
        result = resolve([{"to": outside, "fromRanges": [span(7)]},
                          {"to": child, "fromRanges": [span(11), span(7)]}])
        self.assertTrue(result["partial"])
        self.assertEqual(len(result["hits"]), 1)
        hit = result["hits"][0]
        self.assertEqual(hit["start"], source.encode().index(b"b()"))
        self.assertEqual(hit["call"]["count"], 2)
        self.assertEqual(hit["call"]["node"]["path"], "b.ts")
        fallback = resolve([{"to": child, "fromRanges": []}])
        self.assertEqual(fallback["hits"][0]["path"], "b.ts")
        self.assertEqual(fallback["hits"][0]["start"], 0)
        with self.assertRaises(lsp.NavigationError):
            resolve([{"to": child, "fromRanges": [span(80)]}])
        clipped = resolve([{"to": child}] * 301)
        self.assertTrue(clipped["partial"])
        self.assertEqual(len(clipped["hits"]), 300)

    async def asyncSetUp(self):
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=Path(folder.name)/"project"
        self.root.mkdir()
        self.client=asyncssh.generate_private_key("ssh-ed25519")
        self.host=asyncssh.generate_private_key("ssh-ed25519")
        self.server=await start(self.root,self.client.convert_to_public(),self.host, trash_root=self.root.parent / "trash")
        self.addAsyncCleanup(self.server.wait_closed)
        self.addCleanup(self.server.close)
        self.conn=await self.connect(self.client)
        self.addAsyncCleanup(self.conn.wait_closed)
        self.addCleanup(self.conn.close)

    def connect(self, key, username="duo"):
        return asyncssh.connect("127.0.0.1", self.server.get_port(), username=username,
            known_hosts=([self.host.convert_to_public()],[],[]), client_keys=[key],
            config=None,agent_path=None)

    async def trash(self, request):
        data = json.dumps(request).encode()
        response = await self.conn.run(subsystem="zed-trash", encoding=None,
            input=len(data).to_bytes(4, "big") + data, check=True)
        if len(response.stdout) < 4:
            raise EOFError("Missing trash reply")
        self.assertEqual(len(response.stdout)-4, int.from_bytes(response.stdout[:4],"big"))
        return json.loads(response.stdout[4:])

    def receipt(self, path):
        return dict(id="8052ae40-28d0-4632-9b47-259282a50338", path=str(path.relative_to(self.root)),
                    folder=path.is_dir(), parent=project_id(path.parent.stat()),
                    entry=project_id(path.lstat()), timestamp=1)

    async def test_trash_restart_after_lost_reply(self):
        import mac_login
        target = self.root / "source.txt"
        target.write_text("before disconnect")
        item = self.receipt(target)
        perform = mac_login.trash_request

        def disconnect_before_reply(*args):
            result = perform(*args)
            self.conn.abort()
            return result

        with patch.object(mac_login, "trash_request", disconnect_before_reply):
            with self.assertRaises((asyncssh.Error, ConnectionError, EOFError)):
                await self.trash({"Put":item})
        self.assertFalse(target.exists())
        self.server.close()
        await self.server.wait_closed()

        async def restart(root):
            self.server = await start(root, self.client.convert_to_public(), self.host,
                                      trash_root=self.root.parent / "trash")
            self.addAsyncCleanup(self.server.wait_closed)
            self.addCleanup(self.server.close)
            self.conn = await self.connect(self.client)
            self.addAsyncCleanup(self.conn.wait_closed)
            self.addCleanup(self.conn.close)

        other = self.root.parent / "other"
        other.mkdir()
        await restart(other)
        self.assertEqual(await self.trash("List"), {"Ok":[]})
        self.assertIn("Err", await self.trash({"Restore":item}))
        self.assertFalse((other / target.name).exists())
        await restart(self.root)
        self.assertEqual(await self.trash("List"), {"Ok":[item]})
        self.assertEqual(await self.trash({"Restore":item}), {"Ok":[]})
        self.assertEqual(target.read_text(), "before disconnect")

    async def test_trash_collision(self):
        path = self.root / "dossier [été]"
        path.mkdir()
        (path/"blob").write_bytes(bytes(range(256)))
        item = self.receipt(path)
        self.assertEqual(await self.trash({"Put": item}), {"Ok":[]})
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertEqual(await self.trash("List"), {"Ok":[item]})
        self.assertIn("Err", await self.trash({"Restore":dict(item, path="ailleurs")}))
        path.write_text("new")
        self.assertIn("Err", await self.trash({"Restore":item}))
        self.assertEqual(path.read_text(), "new")
        path.unlink()
        self.assertEqual(await self.trash({"Restore":item}), {"Ok":[]})
        self.assertEqual((path/"blob").read_bytes(), bytes(range(256)))
        self.assertEqual(await self.trash("List"), {"Ok":[]})

    async def test_trash_rejects_replaced_entries_and_links(self):
        f = self.root / "a"
        f.write_text("old")
        item = self.receipt(f)
        f.rename(self.root / "b")
        f.write_text("replacement")
        self.assertIn("Err", await self.trash({"Put":item}))
        self.assertEqual(f.read_text(), "replacement")
        self.assertEqual(await self.trash("List"), {"Ok":[]})
        link = self.root / "link"
        link.symlink_to(f)
        self.assertIn("Err", await self.trash({"Put":self.receipt(link)}))
        self.assertTrue(link.is_symlink())

    async def test_trash_requires_original_directory(self):
        folder = self.root / "folder"
        folder.mkdir()
        f = folder / "a"
        f.write_text("old")
        item = self.receipt(f)
        self.assertIn("Ok", await self.trash({"Put":item}))
        folder.rename(self.root / "old")
        folder.mkdir()
        self.assertIn("Err", await self.trash({"Restore":item}))
        self.assertFalse(f.exists())
        self.assertEqual(await self.trash("List"), {"Ok":[item]})
        folder.rmdir()
        (self.root / "old").rename(folder)
        self.assertIn("Ok", await self.trash({"Restore":item}))
        self.assertEqual(f.read_text(), "old")

    async def test_trash_rejects_invalid_paths(self):
        item = self.receipt(self.root / ".")
        for path in ["", ".", "..", ".Git", "/x", "../x", "a/../x"]:
            self.assertIn("Err", await self.trash({"Put":dict(item, path=path)}))
        self.assertIn("Err", await self.trash({"Put":dict(item, id="../../outside",path="ok")}))

    async def test_other_username(self):
        with self.assertRaises(asyncssh.PermissionDenied):
            await self.connect(self.client, "other")

    async def test_link_mutations(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        (outside / "file").write_text("protected")
        (self.root / "linked").symlink_to(outside)
        (self.root / "source").write_text("keep")
        async with self.conn.start_sftp_client() as sftp:
            with self.assertRaises(asyncssh.SFTPPermissionDenied):
                await sftp.link("source", "hardlink")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.open("linked/file", "w")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.mkdir("linked/new")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.remove("linked/file")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.rename("linked/file", "target")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.posix_rename("source", "linked/file")
        self.assertEqual((outside / "file").read_text(), "protected")
        self.assertEqual(list(outside.iterdir()), [outside / "file"])
        self.assertEqual((self.root / "source").read_text(), "keep")
        self.assertFalse((self.root / "hardlink").exists())

    async def navigation(self, path, text, method="definition", symbol="total", change=None, formatting=None, **more):
        request = dict(path=path, buffers={path: text, **more}, method=method, change=change, formatting=formatting,
                       offset=text.encode().rfind(symbol.encode()) + 1)
        data = json.dumps(request).encode()
        response = await self.conn.run(subsystem="zed-navigation", encoding=None,
                                      input=len(data).to_bytes(4, "big") + data, timeout=21, check=True)
        self.assertEqual(int.from_bytes(response.stdout[:4], "big"), len(response.stdout) - 4)
        return json.loads(response.stdout[4:])

    async def test_navigation_queue(self):
        import asyncio
        import paired_lsp
        queue = paired_lsp.NavigationQueue()
        started = asyncio.Event()
        async def pending():
            async with queue.turn():
                started.set()
        async with queue.turn():
            waiter = asyncio.create_task(pending())
            await asyncio.sleep(0)
            self.assertFalse(started.is_set())
            with self.assertRaises(paired_lsp.NavigationError):
                async with queue.turn():
                    self.fail("Only one waiting draft allowed")
        await asyncio.wait_for(waiter, 1)
        self.assertTrue(started.is_set())
        async with queue.turn():
            cancelled = asyncio.create_task(pending())
            await asyncio.sleep(0)
            cancelled.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await cancelled
            self.assertFalse(queue.slots.locked())

    async def test_format_during_signature(self):
        import asyncio
        import paired_lsp
        running = asyncio.Event()
        (self.root / "a.py").write_text("x=3\n")
        original = paired_lsp.navigate

        async def analyze(request, load_sources):
            if request["method"] == "signatureHelp":
                running.set()
                await asyncio.sleep(0.25)
                return {"server": "basedpyright", "hits": []}
            return await original(request, load_sources)

        with patch.object(paired_lsp, "navigate", analyze):
            first = asyncio.create_task(self.navigation("a.py", "len(", "signatureHelp"))
            await asyncio.wait_for(running.wait(), 2)
            result = await self.navigation("a.py", "x=3\n", "formatting",
                                           formatting=dict(tabSize=4, insertSpaces=True, ranges=[]))
            self.assertIn("Ok", await first)
            self.assertEqual(result["Ok"]["formatted"]["text"], "x = 3\n")

    async def test_format_drafts(self):
        import hashlib
        for path, draft, expected in [
            ("main.rs", "fn main(){let a=1;}\n", "fn main() {\n  let a = 1;\n}\n"),
            ("main.py", "x=3\n", "x = 3\n"),
            ("main.ts", '"🍎";let a=1;\n', '"🍎"; let a = 1;\n'),
        ]:
            target = self.root / path
            target.write_bytes(b"// original\r\n")
            options = dict(tabSize=2, insertSpaces=True, ranges=[])
            response = await self.navigation(path, draft, "formatting", formatting=options)
            output = response["Ok"]["formatted"]
            self.assertEqual(bytes(output["hash"]), hashlib.sha256(draft.encode()).digest())
            self.assertEqual(output["text"], expected)
            self.assertEqual(target.read_bytes(), b"// original\r\n")

    async def test_format_ranges(self):
        for path, prefix, binding in [("a.ts", '"🍎";', "let "), ("a.py", "# 🍎", "")]:
            (self.root / path).write_text("")
            start = prefix + "\n"
            draft = start + "".join(binding + x + "=1;\n" for x in "abc")
            ranges = []
            for name in "ac":
                pos = draft.encode().index((binding + name).encode())
                ranges.append(dict(start=pos, end=pos + len(binding) + 3))
            options = dict(tabSize=4, insertSpaces=True, ranges=ranges)
            response = await self.navigation(path, draft, "rangeFormatting", formatting=options)
            result = response["Ok"]["formatted"]["text"]
            self.assertIn("a = 1", result)
            self.assertIn("b=1", result)
            self.assertIn("c = 1", result)

    async def test_format_invalid(self):
        path = self.root / "main.rs"
        path.write_text("")
        opts = dict(tabSize=4, insertSpaces=True)
        for ranges in [[], [dict(start=0, end=1)], [dict(start=0, end=3)] * 2, [dict(start=0, end=4)]]:
            response = await self.navigation(path.name, "🍎", "rangeFormatting",
                                             formatting=dict(opts, ranges=ranges))
            self.assertIn("Err", response)
        for value in (True, 0, "4", 100):
            response = await self.navigation(path.name, "", "formatting",
                                             formatting=dict(opts, tabSize=value, ranges=[]))
            self.assertIn("Err", response)

    async def test_format_edits(self):
        from paired_format import apply_edits, NavigationError
        def edit(a, b, text):
            return dict(range=dict(start=dict(line=0, character=a), end=dict(line=0, character=b)), newText=text)
        first = edit(2, 4, "a")
        self.assertEqual(apply_edits("🍎xyz", [first, first]), "🍎az")
        with self.assertRaises(NavigationError):
            apply_edits("🍎xyz", [first, edit(3, 5, "b")])

    async def test_inlay_hint_python_draft(self):
        path = self.root / "main.py"
        path.write_bytes(b"x = 0\r\n")
        draft = 'def scale(x: int) -> int:\n    return x * 2\n"🍎"; v = scale(3)\n'
        result = await self.navigation(path.name, draft, "inlayHint", "scale")
        hints = result["Ok"]["hints"]
        self.assertIn("x=", [item["label"] for item in hints])
        hint = next(item for item in hints if item["label"] == ": int")
        self.assertEqual(hint["position"], {"line": 2, "character": 7})
        self.assertEqual(hint["textEdits"][0]["newText"], ": int")
        self.assertEqual(path.read_bytes(), b"x = 0\r\n")

    async def test_inlay_hint_javascript_labels(self):
        (self.root / "app.js").write_text("")
        source = 'function calc(price, count) {return price * count;}\n"🍎"; let sum = calc(3, 5);\n'
        result = await self.navigation("app.js", source, "inlayHint", "calc")
        hints = result["Ok"]["hints"]
        self.assertIn("price:", [item["label"] for item in hints])
        self.assertIn("count:", [item["label"] for item in hints])
        for item in hints:
            self.assertIsInstance(item["label"], str)
            self.assertFalse({"data", "command", "location"} & item.keys())

    async def test_inlay_hint_validation(self):
        from paired_lsp import clean_hint, NavigationError
        pos = dict(line=0, character=2)
        def hint(**kw):
            return clean_hint(dict(position=pos, label=": int", **kw), ["🍎ab"])
        self.assertIsNone(clean_hint(dict(position=pos, label=[dict(value="x", command="run")]), ["🍎ab"]))
        with self.assertRaises((UnicodeError, NavigationError)):
            clean_hint(dict(position=dict(line=0, character=1), label="x"), ["🍎ab"])
        change = dict(range=dict(start=pos, end=dict(line=0, character=4)), newText=": int")
        self.assertIsNone(hint(textEdits=[change, change]))
        self.assertIsNone(hint(textEdits=[dict(change, newText="x\0y")]))
        self.assertIsNone(hint(textEdits=[dict(change, annotationId="op")]))
        self.assertNotIn("textEdits", hint(data={"command": "run"}))

    async def test_code_action_spelling_and_import(self):
        (self.root / "prix.ts").write_text("export const count = 2;\n")
        original = self.root / "app.ts"
        original.write_text("unchanged")
        source = 'const amount = 5;\n"🍎"; console.log(amunt);\n'
        response = await self.navigation("app.ts", source, "codeAction", "amunt")
        start = source.encode().index(b"amunt")
        self.assertIn([dict(start=start, end=start+5, text="amount")],
                      [fix["edits"] for fix in response["Ok"]["fixes"]])
        response = await self.navigation("app.ts", "console.log(count);\n", "codeAction", "count")
        self.assertIn([dict(start=0, end=0, text='import { count } from "./prix";\n\n')],
                      [fix["edits"] for fix in response["Ok"]["fixes"]])
        self.assertEqual(original.read_text(), "unchanged")

    async def test_code_action_rejects_mixed_edits(self):
        from paired_lsp import text_fix
        uri = (self.root / "a.py").as_uri()
        span = {"start": {"line": 0, "character": 0}, "end": {"line": 0, "character": 1}}
        delete = dict(range=span, newText="")
        edit = dict(changes={uri: [delete]})
        def fix(**kw):
            return text_fix(dict(title="Fix", **kw), "basedpyright", uri, "abc")
        self.assertEqual(fix(edit=edit)["edits"], [dict(start=0, end=1, text="")])
        self.assertIsNone(fix(edit=edit, command=dict(command="run")))
        self.assertIsNone(fix(edit=edit, disabled={"reason": "unavailable"}))
        self.assertIsNone(fix(edit=dict(changes={uri: [delete], uri+"2": [delete]})))
        self.assertIsNone(fix(edit=dict(changes={uri: [delete, delete]})))
        self.assertIsNone(fix(edit=dict(changes={uri: [dict(delete, annotationId="a")]})))
        for item in (dict(kind="create", uri=uri),
                     dict(textDocument=dict(uri=uri, version=2), edits=[delete])):
            self.assertIsNone(fix(edit=dict(documentChanges=[item])))

    async def test_signature_import_and_utf16(self):
        (self.root / "taux.ts").write_text("export function taxe(ancien: number) {}\n")
        (self.root / "prix.ts").write_text("")
        caller = 'import {taxe} from "./taux";\n"🍎"; taxe(2, 4);\n'
        request = await self.navigation(
            "prix.ts", caller, "signatureHelp", symbol=",",
            **{"taux.ts": "export function taxe(prix: number, taux: number) { return prix * taux; }\n"})
        item = request["Ok"]["signatureHelp"]["signatures"][0]
        self.assertEqual(item["activeParameter"], 1)
        self.assertIn("taux: number", item["label"])
        self.assertNotIn("ancien", item["label"])
        self.assertIn("ancien", (self.root / "taux.ts").read_text())
        self.assertEqual("", (self.root / "prix.ts").read_text())

    async def test_signature_empty(self):
        (self.root / "vide.py").write_text("")
        response = await self.navigation("vide.py", "valeur = 1\n", "signatureHelp", symbol="=")
        self.assertFalse(response["Ok"].get("signatureHelp", {}).get("signatures"))

    def test_signature_limits(self):
        from paired_lsp import NavigationError, signature_results
        item = {"label": "f(🍎, x)", "parameters": [{"label": [2, 4]}, {"label": [6, 7]}],
                "documentation": {"kind": "markdown", "value": "a" * 17000},
                "command": {"command": "ignored"}}
        result = signature_results({"signatures": [item], "activeSignature": 7, "activeParameter": 1}, "vtsls")
        self.assertTrue(result["partial"])
        self.assertIsNone(result["signatureHelp"]["activeSignature"])
        signature = result["signatureHelp"]["signatures"][0]
        self.assertEqual(signature["activeParameter"], 1)
        self.assertEqual(len(signature["documentation"]), 16384)
        self.assertNotIn("command", signature)
        self.assertEqual(signature["parameters"][0]["label"], [2, 4])
        for malformed in (None, {}, {"label": "f", "parameters": [{"label": [0, 3]}]},
                          {"label": "f", "parameters": [{"label": [False, 1]}]}):
            with self.assertRaises(NavigationError):
                signature_results({"signatures": [malformed]}, "vtsls")
        with self.assertRaises(NavigationError):
            signature_results({"signatures": [item] * 257}, "vtsls")

    async def test_completion_members(self):
        for path, draft, label in [
            ("demo.py", "class Cart:\n    def price(self): return 42\nprint('🍎', Cart().pri)\n", "price"),
            ("demo.ts", 'const cart = {price: 42};\n"🍎"; cart.pri\n', "price"),
            ("demo.js", 'const cart = {price: 42};\n"🍎"; cart.pri\n', "price"),
            ("lib.rs", 'struct Cart;\nimpl Cart { fn price(&self, n:i32)->i32 {n*2} }\n'
             'fn run(){ let _ = "🍎"; Cart.pri }\n', "price(…)"),
        ]:
            with self.subTest(path=path):
                (self.root / path).write_text("")
                result = await self.navigation(path, draft, "completion", symbol="i")
                self.assertIn("Ok", result)
                items = result["Ok"]["suggestions"]
                candidate = next(c for c in items if c["item"]["label"] == label)
                self.assertNotIn("command", candidate["item"])
                self.assertNotIn("data", candidate["item"])
                if candidate["span"]:
                    span = candidate["span"]
                    self.assertEqual(draft.encode()[span["start"]:span["end"]], b"pri")
                if path.endswith(".rs"):
                    self.assertEqual(candidate["item"]["insertTextFormat"], 2)
                    self.assertIn("{1:n}", candidate["text"])
                else:
                    self.assertEqual(candidate["text"], "price")
                self.assertEqual((self.root / path).read_text(), "")

    async def test_completion_imported_draft(self):
        (self.root / "prices.ts").write_text("export const cart = { old: 1 };\n")
        draft = 'import { cart } from "./prices";\ncart.pri\n'
        (self.root / "demo.ts").write_text(draft)
        result = await self.navigation("demo.ts", draft, "completion", symbol="i",
                                       **{"prices.ts": "export const cart = { price: 42 };\n"})
        items = [c["text"] for c in result["Ok"]["suggestions"]]
        self.assertIn("price", items)
        self.assertNotIn("old", items)

    async def test_completion_limits(self):
        from paired_lsp import completion_results, to_position, NavigationError
        text = "🍎.pr"
        offset = len(text.encode())
        def complete(items):
            return completion_results(items, text, offset, to_position(text, offset), "vtsls")
        result = complete([{"label":"command", "command":{"command":"untrusted"}},
                           {"label":"external", "additionalTextEdits":[{}]},
                           {"label":"safe", "data":{"uri":"untrusted"}}])
        self.assertEqual([i["item"] for i in result["suggestions"]], [{"label":"safe"}])
        result = complete([{"label":str(i)} for i in range(310)] + [{"label":"price"}])
        self.assertTrue(result["partial"])
        self.assertEqual(len(result["suggestions"]), 300)
        self.assertEqual(result["suggestions"][0]["text"], "price")
        with self.assertRaises((ValueError, NavigationError)):
            complete([{"label":"bad", "textEdit":{"newText":"bad", "range":{
                "start":{"line":0,"character":1},"end":{"line":0,"character":5}}}}])

    async def test_project_diagnostics_closed_and_drafts(self):
        import hashlib
        (self.root / "pkg").mkdir()
        (self.root / "node_modules").mkdir()
        (self.root / "node_modules/bad.ts").write_text("wrong")
        (self.root / "other.py").symlink_to(self.root / "pkg/price.py")
        files = {"app.py": "n: int = 1\n", "pkg/price.py": 'price: int = "🦀"\r\n',
                 "regular.py": "ok = True\n", "api.ts": 'export const x: number = "broken";\n',
                 "ok.ts": 'export const x: number = 1;\n', "lib.rs": "fn f(){ let = ; }\n"}
        for path, data in files.items():
            (self.root / path).write_bytes(data.encode())
        draft = 'label = "🍎"; n: int = "prix"\n'
        result = await self.navigation("app.py", draft, "projectDiagnostics")
        report = result["Ok"]
        self.assertFalse(report["partial"], report["description"])
        self.assertEqual(report["checked"], {"basedpyright": 3, "vtsls": 2, "rust-analyzer": 1})
        errors = {h["path"]: h for h in report["hits"] if h["diagnostic"]["severity"] == 1}
        self.assertEqual(set(errors), {"pkg/price.py", "app.py", "api.ts", "lib.rs"}, report)
        self.assertIn("🦀", errors["pkg/price.py"]["preview"])
        self.assertTrue(all("excerpt" not in hit for hit in report["hits"]))
        self.assertEqual(errors["app.py"]["hash"], list(hashlib.sha256(draft.encode()).digest()))
        for path, data in files.items():
            self.assertEqual((self.root / path).read_bytes(), data.encode())

    async def test_project_diagnostics_agent_excerpts(self):
        import paired_lsp
        text = "private\n🦀\nline\nfirst\nsecond\nthree\nfour\nsecret\n"
        start = text.encode().index(b"first")
        hit = dict(path="file.py", line=4, start=start, end=start+8)
        paired_lsp.agent_excerpts({"file.py": text}, [hit])
        self.assertEqual(hit["excerpt"], dict(first=2, text="🦀\nline\nfirst\nsecond\nthree\nfour"))
        huge = dict(path="file.py", line=1, start=0, end=0)
        paired_lsp.agent_excerpts({"file.py": "x"*32769}, [huge])
        self.assertNotIn("excerpt", huge)
        (self.root / "file.py").write_text("n: int = 0\n")
        draft = '# private\n# 🦀\n# costs\nn: int = "bad"\n# test\n# end\n# secret\n'
        result = await paired_lsp.navigate(
            dict(buffers={"file.py": draft}, method="projectDiagnostics", agent_excerpts=True),
            lambda server, buffers: (buffers, {}))
        self.assertEqual(result["hits"][0]["excerpt"], dict(first=2,
                         text='# 🦀\n# costs\nn: int = "bad"\n# test\n# end'))

    async def test_project_diagnostics_partial_and_filter(self):
        (self.root / "a.py").write_text("x = 0\n")
        (self.root / "broken.ts").write_bytes(b"\xff")
        draft = "import os\nn: int = 'bad'\n"
        report = (await self.navigation("a.py", draft, "projectDiagnostics"))["Ok"]
        self.assertTrue(report["partial"])
        self.assertIn("vtsls", report["description"])
        self.assertEqual(report["checked"], {"basedpyright": 1})
        self.assertEqual([h["diagnostic"]["severity"] for h in report["hits"]], [1, 2], report)
        self.assertIn("Err", await self.navigation("../secret.py", draft, "projectDiagnostics"))

    async def test_project_diagnostics_cap_and_priority(self):
        (self.root / "app.py").write_text("n = 1\n")
        draft = "".join(f"import os as unused_{n}\n" for n in range(305)) + 'n: int = "bad"\n'
        report = (await self.navigation("app.py", draft, "projectDiagnostics"))["Ok"]
        self.assertTrue(report["partial"])
        self.assertEqual(len(report["hits"]), 300)
        self.assertEqual(report["hits"][0]["diagnostic"]["code"], "reportAssignmentType")
        self.assertEqual(report["hits"][0]["line"], 306)
        self.assertEqual(report["hits"][-1]["diagnostic"]["severity"], 2)

    async def test_diagnostics_drafts(self):
        for path, broken, clean, code, target in [
            ("demo.py", 'label = "🍎"; n: int = "prix"\n', "n: int = 1\n", "reportAssignmentType", '"prix"'),
            ("demo.ts", 'const label = "🍎"; const n: number = "prix";\n', "const n: number = 1;\n", "2322", "n"),
            ("lib.rs", 'pub fn f() { let _ = "🍎"; let _n: i32 = "prix"; }\n',
             "pub fn f() {}\n", "E0308", '"prix"'),
        ]:
            with self.subTest(path=path):
                (self.root / path).write_text(clean)
                result = await self.navigation(path, broken, "diagnostics", symbol="prix")
                self.assertIn("Ok", result)
                hits = result["Ok"]["hits"]
                errors = [h for h in hits if h["diagnostic"]["code"] == code]
                self.assertEqual(len(errors), 1, hits)
                error, = errors
                self.assertEqual(error["diagnostic"]["severity"], 1)
                self.assertEqual(broken.encode()[error["start"]:error["end"]].decode(), target)
                self.assertEqual(error["path"], path)
                self.assertEqual((self.root / path).read_text(), clean)
                result = await self.navigation(path, clean, "diagnostics", symbol=clean[0])
                self.assertEqual(result["Ok"]["hits"], [])

    async def test_diagnostics_rust_syntax(self):
        draft = "pub fn f() { let _ = ; }\n"
        (self.root / "lib.rs").write_text(draft)
        result = await self.navigation("lib.rs", draft, "diagnostics", symbol="let")
        hit = next(h for h in result["Ok"]["hits"] if h["diagnostic"]["code"] == "syntax-error")
        self.assertEqual(hit["start"], draft.index(";"))
        self.assertEqual(hit["end"], hit["start"])

    async def test_diagnostics_version_and_scope(self):
        from paired_lsp import Connection
        from unittest.mock import AsyncMock
        rpc = Connection(None, self.root)
        def publish(uri, version, diagnostics):
            return {"method": "textDocument/publishDiagnostics", "params": {
                "uri": uri, "version": version, "diagnostics": diagnostics}}
        path = (self.root / "main.py").as_uri()
        rpc.receive = AsyncMock(side_effect=[
            publish((self.root / "other.py").as_uri(), 1, ["other"]),
            publish(path, 0, ["stale"]),
            publish(path, 1, ["current"]),
        ])
        self.assertEqual(await rpc.dispatch(diagnostics_uri=path), ["current"])

    async def test_diagnostics_import(self):
        source = 'import { cost } from "./cost";\nconst amount: number = cost();\n'
        (self.root / "main.ts").write_text(source)
        (self.root / "cost.ts").write_text("export function cost(){return 42;}\n")
        result = await self.navigation("main.ts", source, "diagnostics", symbol="amount",
                                       **{"cost.ts": 'export function cost(){return "error";}\n'})
        self.assertIn("2322", [h["diagnostic"]["code"] for h in result["Ok"]["hits"]])
        self.assertIn("Err", await self.navigation("main.ts", source, "workspace/executeCommand"))

    async def test_navigation_rust(self):
        (self.root / "src").mkdir()
        (self.root / "src/lib.rs").write_text("mod calc;\n")
        draft = 'mod calc;\npub fn run()->i32 { let _ = "🌍"; calc::total() }\n'
        module = "/// Valeur TTC\r\npub fn total()->i32 {42}\r\n"
        (self.root / "src/calc.rs").write_bytes(module.encode())
        (self.root / "build.rs").write_text("fn main(){ panic!() }")
        (self.root / "Cargo.toml").write_text("invalid [")
        (self.root / "rust-project.json").write_text("invalid")
        result = await self.navigation("src/lib.rs", draft)
        self.assertIn("Ok", result)
        self.assertEqual(result["Ok"]["server"], "rust-analyzer")
        hit, = result["Ok"]["hits"]
        self.assertEqual((hit["path"], hit["start"]), ("src/calc.rs", module.replace("\r","").index("total")))
        docs = await self.navigation("src/lib.rs", draft, "hover")
        self.assertIn("Valeur TTC", docs["Ok"]["description"])
        refs = await self.navigation("src/lib.rs", draft, "references")
        self.assertEqual([(h["path"], h["start"]) for h in refs["Ok"]["hits"]],
                         [("src/calc.rs", hit["start"]), ("src/lib.rs", draft.encode().index(b"total"))])

    async def test_rename_rust(self):
        source = "mod calc;\nfn total(){}\nfn main(){ total(); calc::total(); }\n"
        (self.root / "main.rs").write_text(source)
        (self.root / "calc.rs").write_text("pub fn total(){}\n")
        result = await self.navigation("main.rs", source, "rename", change={"old":"total","new":"montant"})
        self.assertIn("Ok", result)
        hits = result["Ok"]["hits"]
        self.assertEqual([(h["path"], h["start"], h["edit"]["after"]) for h in hits],
                         [("calc.rs", 7, "montant"), ("main.rs", source.rindex("total"), "montant")])
        self.assertEqual((self.root / "main.rs").read_text(), source)
        for word in ("fn", "self", "_", "gen", "$x"):
            from paired_lsp import validate_name, NavigationError
            with self.assertRaises(NavigationError):
                validate_name("rust-analyzer", word)

    async def test_rust_package(self):
        (self.root / "src").mkdir()
        (self.root / "Cargo.toml").write_text(
            '[package]\nname = "my-clock"\nedition = "2021"\n[lib]\npath = "src/clock.rs"\n')
        lib = "pub mod system;\npub use system::RealClock;\n"
        module = "pub trait Clock {}\npub struct RealClock;\nimpl Clock for RealClock {}\n"
        main = "fn main(){ let actual = my_clock::RealClock; let _ = actual; }\n"
        for name, text in [("clock", lib), ("system", module), ("main", main)]:
            (self.root / f"src/{name}.rs").write_text(text)
        result = await self.navigation("src/main.rs", main, "typeDefinition", symbol="actual")
        hit, = result["Ok"]["hits"]
        self.assertEqual((hit["path"], hit["line"]), ("src/system.rs", 2))
        result = await self.navigation("src/system.rs", module, "implementation", symbol="Clock {}\npub")
        self.assertEqual([h["line"] for h in result["Ok"]["hits"]], [3])
        result = await self.navigation("src/system.rs", module, "references", symbol="RealClock")
        self.assertEqual({h["path"] for h in result["Ok"]["hits"]},
                         {"src/clock.rs", "src/main.rs", "src/system.rs"})

    async def test_rust_scope(self):
        from mac_login import navigation_sources
        outside = self.root.parent / "secret.rs"
        outside.write_text("pub fn total(){}")
        (self.root / "secret.rs").symlink_to(outside)
        (self.root / "target").mkdir()
        (self.root / "target/generated.rs").write_text("pub fn total(){}")
        source = 'mod secret;\nfn main(){ secret::total(); }\n'
        (self.root / "main.rs").write_text(source)
        self.assertEqual(navigation_sources(self.root, self.root.stat(), "rust-analyzer", {}),
                         ({"main.rs": source}, {}))
        result = await self.navigation("main.rs", source)
        self.assertEqual(result["Ok"]["hits"], [])
        self.assertIn("Err", await self.navigation("secret.rs", "pub fn total(){}"))

    async def test_rename_python_draft(self):
        original = "total = 42\n"
        draft = "from calc import total\nprint('🌍', total(3))\n"
        (self.root / "main.py").write_text(original)
        (self.root / "calc.py").write_bytes(b"def total(n: int) -> int:\r\n    return n + 1\r\n")
        (self.root / "second.py").write_text("from calc import total\nprint(total(4))\n")
        (self.root / "unrelated.py").write_text("total = 1\nprint(total)\n")
        prepared = await self.navigation("main.py", draft, "rename")
        self.assertEqual(prepared["Ok"]["description"], "total")
        result = await self.navigation("main.py", draft, "rename", change={"old": "total", "new": "coût"})
        self.assertIn("Ok", result)
        hits = result["Ok"]["hits"]
        self.assertEqual([h["path"] for h in hits], ["calc.py", "main.py", "main.py", "second.py", "second.py"])
        self.assertEqual(draft.encode()[hits[2]["start"]:hits[2]["end"]], b"total")
        self.assertEqual({h["edit"]["after"] for h in hits}, {"coût"})
        self.assertIn("🌍", hits[2]["edit"]["prefix"])
        self.assertEqual((self.root / "main.py").read_text(), original)
        self.assertIn("Err", await self.navigation("main.py", draft, "rename", change={"old":"x", "new":"foo"}))
        self.assertIn("Err", await self.navigation("main.py", draft, "rename", change={"old":"total", "new":"class"}))

    async def test_rename_typescript_alias_and_shorthand(self):
        use = "import { total } from './calc'\nconsole.log('😀', total(1))\n"
        impl = "export function total(n:number){return n+1}\n"
        (self.root / "main.ts").write_text(use)
        (self.root / "calc.ts").write_text(impl)
        (self.root / "other.ts").write_text("import {total} from './calc'\nexport const data = { total }\n")
        change = {"old": "total", "new": "amount"}
        local = await self.navigation("main.ts", use, "rename", change=change)
        self.assertEqual([hit["edit"]["after"] for hit in local["Ok"]["hits"]], ["total as amount", "amount"])
        result = await self.navigation("calc.ts", impl, "rename", change=change)
        self.assertEqual(len(result["Ok"]["hits"]), 5)
        self.assertEqual(result["Ok"]["hits"][-1]["edit"]["after"], "total: amount")
        self.assertEqual((self.root / "calc.ts").read_text(), impl)

    async def test_rename_rejects_partial_or_ambiguous_edits(self):
        from paired_lsp import NavigationError, rename_results
        uri = (self.root / "a.py").as_uri()
        outside = (self.root.parent / "other.py").as_uri()
        def edit(start, end):
            return {"newText": "name", "range": {"start":{"line":0,"character":start},
                                                 "end":{"line":0,"character":end}}}
        for change in [
            {"changes": {uri: [edit(0, 3)], outside: [edit(0, 2)]}},
            {"documentChanges": [{"kind": "rename", "oldUri": uri, "newUri": outside}]},
            {"documentChanges": [{"textDocument": {"uri": uri, "version": 4}, "edits": [edit(0, 3)]}]},
            {"changes": {uri: [edit(0, 3), edit(1, 4)]}},
            {"changes": {uri: [edit(0, 2), edit(0, 2)]}},
            {"changes": {uri: [edit(0, 7)]}},
            {"changes": {uri: [edit(0, 5)] * 301}},
        ]:
            with self.assertRaises((NavigationError, UnicodeDecodeError)):
                rename_results(self.root, {"a.py": "total 😀"}, change, "basedpyright")

    async def test_navigation_scope(self):
        from mac_login import navigation_sources
        outside = self.root.parent / "outside.py"
        outside.write_text("hidden")
        (self.root / "link.py").symlink_to(outside)
        os.link(outside, self.root / "alias.py")
        (self.root / ".git").mkdir()
        (self.root / ".git/ignored.py").write_text("private")
        (self.root / "other").symlink_to(self.root.parent)
        (self.root / "main.py").write_text("total = 1")
        (self.root / "pyrightconfig.json").write_text("{}")
        self.assertEqual(navigation_sources(self.root, self.root.stat(), "basedpyright", {}),
                         ({"main.py": "total = 1"}, {}))
        for path in ("../outside.py", "link.py", "alias.py", "other/outside.py", ".git/ignored.py"):
            self.assertIn("Err", await self.navigation(path, "total"))
        self.assertIn("Err", await self.navigation("main.py", "total", "workspace/executeCommand"))
        self.assertIn("Err", await self.navigation("main.py", "total", **{"../other.py": "total"}))
        with self.assertRaises(asyncssh.ChannelOpenError):
            await self.conn.run("zed-navigation", timeout=3)

    async def test_navigation_python(self):
        original = "total = 42\n"
        draft = "from calc import total\nprint('🌍', total(3))\n"
        (self.root / "main.py").write_text(original)
        (self.root / "calc.py").write_bytes(b"def total(n: int) -> int:\r\n    return n + 1\r\n")
        (self.root / "second.py").write_text("from calc import total\nprint(total(4))\n")
        (self.root / "unrelated.py").write_text("total = 1\nprint(total)\n")
        result = await self.navigation("main.py", draft, "references")
        self.assertIn("Ok", result)
        hits = result["Ok"]["hits"]
        self.assertEqual([h["path"] for h in hits], ["calc.py", "main.py", "main.py", "second.py", "second.py"])
        self.assertEqual(draft.encode()[hits[2]["start"]:hits[2]["end"]], b"total")
        hover = await self.navigation("main.py", draft, "hover")
        self.assertIn("int", hover["Ok"]["description"])
        self.assertEqual((self.root / "main.py").read_text(), original)

    async def test_navigation_typescript(self):
        draft = "import { total } from './calc'\nconsole.log('😀', total(1))\n"
        (self.root / "main.ts").write_text("")
        (self.root / "calc.ts").write_text("export function total(n:number){return n+1}\n")
        (self.root / "other.ts").write_text("import {total} from './calc'\ntotal(2)\n")
        for method in ("definition", "references"):
            result = await self.navigation("main.ts", draft, method)
            self.assertIn("Ok", result)
            hits = result["Ok"]["hits"]
            self.assertEqual(len(hits), 1 if method == "definition" else 5)
            self.assertEqual((hits[0]["path"], hits[0]["start"], hits[0]["end"]), ("calc.ts", 16, 21))
        self.assertFalse((self.root / "tsconfig.json").exists())

    async def test_navigation_implementation_and_type(self):
        text = ("interface Cache { get(): number }\n"
                "class Live implements Cache { get(){ return 1 } }\n"
                "const instance: Cache = new Live()\ninstance.get()\n")
        (self.root / "main.ts").write_text(text)
        result = await self.navigation("main.ts", text, "implementation", "Cache")
        self.assertEqual(result["Ok"]["hits"][0]["line"], 2)
        result = await self.navigation("main.ts", text, "typeDefinition", "instance")
        self.assertEqual(result["Ok"]["hits"][0]["line"], 1)
        self.assertTrue(result["Ok"]["partial"])
        local = await self.navigation("main.ts", "export " + text, "typeDefinition", "instance")
        self.assertFalse(local["Ok"]["partial"])
        self.assertEqual(local["Ok"]["hits"][0]["start"], 17)

    async def test_unrelated_key(self):
        with self.assertRaises(asyncssh.PermissionDenied):
            await self.connect(asyncssh.generate_private_key("ssh-ed25519"))

    async def test_git_comparison_over_ssh(self):
        async def git(command, revision=""):
            data = json.dumps(dict(command=command,revision=revision)).encode()
            response = await self.conn.run(subsystem="zed-git", encoding=None,
                input=len(data).to_bytes(4,"big") + data, check=True)
            self.assertEqual(len(response.stdout)-4, int.from_bytes(response.stdout[:4],"big"))
            reply = json.loads(response.stdout[4:])
            self.assertIn("Ok", reply)
            return reply["Ok"]

        async def commit(text):
            file.write_text(text+"\n")
            status = await git("Status")
            staged = await git({"Stage":"app.rs"}, status["revision"])
            return await git({"Commit":text}, staged["revision"])

        await git("Init")
        file = self.root / "app.rs"
        base = await commit("base")
        await git({"Branch":"duo/topic"}, base["revision"])
        await commit("feature")
        file.write_text("working\n")
        index = (self.root/".git/index").read_bytes()
        for target, old in [("DefaultBranch","base"), ("Head","feature")]:
            page = (await git({"Compare":{"base":target}}))["comparison"]
            self.assertEqual(page["total"], 1)
            result = await git({"Compare":dict(page["query"],file="app.rs")})
            self.assertEqual(result["branch"], "duo/topic")
            self.assertIn("-"+old+"\n+working", result["comparison"]["patch"])
        self.assertEqual(index, (self.root/".git/index").read_bytes())

    async def test_git_is_not_a_shell(self):
        for command in ("zed-git", "git status"):
            with self.assertRaises(asyncssh.ChannelOpenError):
                await self.conn.run(command, timeout=3)
        with self.assertRaises(asyncssh.ChannelOpenError):
            await self.conn.create_process(subsystem="unrelated")
        with self.assertRaises(asyncssh.ChannelOpenError):
            await self.conn.create_process()

    async def test_git_metadata_is_private(self):
        (self.root / ".git").mkdir()
        (self.root / ".git/config").write_bytes(b"fixture")
        async with self.conn.start_sftp_client() as sftp:
            self.assertNotIn(".git", await sftp.listdir("."))
            for name in (".git/config",".GIT/config"):
                with self.assertRaises(asyncssh.SFTPError):
                    await sftp.open(name,"wb")
        self.assertEqual((self.root / ".git/config").read_bytes(),b"fixture")

    async def test_no_exec(self):
        with self.assertRaises(asyncssh.ChannelOpenError):
            await self.conn.run("true",timeout=3)

    async def test_replaced_parent(self):
        folder = self.root / "folder"
        folder.mkdir()
        outside = self.root.parent / "outside"
        outside.mkdir()
        (outside / "file").write_text("protected")
        original_open = os.open

        def swap_before_open(name, *args, **kwargs):
            if name == b"file" and not folder.is_symlink():
                folder.rename(self.root / "original")
                folder.symlink_to(outside)
            return original_open(name, *args, **kwargs)

        async with self.conn.start_sftp_client() as sftp:
            with patch("mac_login.os.open", side_effect=swap_before_open):
                async with sftp.open("folder/file", "w") as file:
                    await file.write("safe")
            self.assertEqual((self.root / "original/file").read_text(), "safe")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.open("folder/file", "w")
        self.assertEqual((outside / "file").read_text(), "protected")

    async def test_tree_copy_staging_replaced(self):
        stage = self.root / ".zed-5c298963-c712-43ae-8428-424859aab923"
        stage.write_text("staged")
        async with self.conn.start_sftp_client() as sftp:
            ticket = await sftp.realpath("//rename/" + stage.name)
            target = await sftp.realpath("//current/result")
            stage.rename(self.root / "previous")
            stage.write_text("replacement")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.rename(ticket, target)
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.remove(ticket)
        self.assertEqual(stage.read_text(), "replacement")
        self.assertFalse((self.root / "result").exists())

    async def test_tree_copy_strict_listing(self):
        src = self.root / "src"
        src.mkdir()
        (src / "asset.bin").write_bytes(bytes(range(256)))
        (src / "empty").mkdir()
        async with self.conn.start_sftp_client() as sftp:
            self.assertEqual(set(await sftp.listdir("//copy-tree/src")), {"asset.bin", "empty"})
            (src / "link").symlink_to("asset.bin")
            self.assertNotIn("link", await sftp.listdir("/src"))
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.listdir("//copy-tree/src")
            (src / "link").unlink()
            (src / ".git").mkdir()
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.listdir("//copy-tree/src")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.listdir("//copy-tree/../src")

    async def test_tree_move_identity(self):
        src = self.root / "source"
        dst = self.root / "target"
        src.mkdir()
        dst.mkdir()
        file = src / "config.py"
        file.write_text("answer = 42\n")
        original = file.stat()
        async with self.conn.start_sftp_client() as sftp:
            ticket = await sftp.realpath("//rename/source/config.py")
            target = await sftp.realpath("//current/target/config.py")
            dst.rename(self.root / "previous")
            dst.mkdir()
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.rename(ticket, target)
            self.assertTrue(file.is_file())
            self.assertFalse((dst / file.name).exists())
            fresh = await sftp.realpath("//current/target/config.py")
            self.assertNotEqual(fresh, target)
            await sftp.rename(ticket, fresh)
            self.assertTrue(os.path.samestat(original, (dst / file.name).stat()))
            self.assertFalse(file.exists())
            inverse = await sftp.realpath("//rename/target/config.py")
            await sftp.rename(inverse, await sftp.realpath("//current/source/config.py"))
        self.assertTrue(os.path.samestat(original, file.stat()))

    async def test_tree_move_collision(self):
        folder = self.root / "src"
        folder.mkdir()
        (folder / "main").write_text("new")
        target = self.root / "archive"
        target.mkdir()
        async with self.conn.start_sftp_client() as sftp:
            ticket = await sftp.realpath("//rename/src")
            destination = await sftp.realpath("//current/archive/src")
            (target / "src").mkdir()
            (target / "src/main").write_text("old")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.rename(ticket, destination)
        self.assertEqual((target / "src/main").read_text(), "old")
        self.assertEqual((folder / "main").read_text(), "new")

    async def test_tree_rename_identity(self):
        src = self.root / "src"
        src.mkdir()
        original = src / "config"
        original.write_text("same")
        async with self.conn.start_sftp_client() as sftp:
            ticket = await sftp.realpath("//rename/src/config")
            dest = await sftp.realpath("//current/src/target")
            original.rename(src / "original")
            original.write_text("same")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.rename(ticket, dest)
            self.assertTrue(original.exists())
            ticket = await sftp.realpath("//rename/src/config")
            src.rename(self.root / "previous")
            src.mkdir()
            (self.root / "previous/config").rename(original)
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.rename(ticket, dest)
            self.assertTrue(original.exists())
            self.assertFalse((src / "target").exists())

    async def test_tree_rename_collision(self):
        (self.root / "config").write_text("mine")
        async with self.conn.start_sftp_client() as sftp:
            ticket = await sftp.realpath("//rename/config")
            dest = await sftp.realpath("//current/target")
            (self.root / "target").write_text("other")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.rename(ticket, dest)
        self.assertEqual((self.root / "config").read_text(), "mine")
        self.assertEqual((self.root / "target").read_text(), "other")

    async def test_tree_rename_folder(self):
        folder = self.root / "src.v1"
        folder.mkdir()
        file = folder / "café.py"
        file.write_text("draft")
        original = file.stat()
        async with self.conn.start_sftp_client() as sftp:
            ticket = await sftp.realpath("//rename/src.v1")
            dest = await sftp.realpath("//current/src.v2")
            await sftp.rename(ticket, dest)
            self.assertFalse(folder.exists())
            inverse = await sftp.realpath("//rename/src.v2")
            self.assertEqual(inverse, ticket.removesuffix("v1") + "v2")
            await sftp.rename(inverse, await sftp.realpath("//current/src.v1"))
        self.assertTrue(os.path.samestat(file.stat(), original))
        self.assertEqual(file.read_text(), "draft")

    async def test_document_parent_survives_renewal_but_not_replacement(self):
        folder = self.root / "src"
        folder.mkdir()
        (folder / "config").write_text("template")
        async with self.conn.start_sftp_client() as sftp:
            config = await sftp.realpath("//current/src/config")
            self.assertEqual(config, f"//{project_id(folder.stat())}/src/config")
            async with sftp.open(config) as file:
                self.assertEqual(await file.read(), "template")
            new = await sftp.realpath("//current/src/new")
            async with sftp.open(new, "x") as file:
                await file.write("draft")
            copy = await sftp.realpath("//current/src/copy")
            await sftp.rename(new, copy)

        host = asyncssh.generate_private_key("ssh-ed25519")
        async with await start(self.root, self.client.convert_to_public(), host) as renewed:
            async with asyncssh.connect(
                    "127.0.0.1", renewed.get_port(), username="duo",
                    known_hosts=([host.convert_to_public()], [], []),
                    client_keys=[self.client], config=None, agent_path=None) as conn, \
                    conn.start_sftp_client() as sftp:
                self.assertEqual(await sftp.realpath("//current/src/config"), config)
                async with sftp.open(new, "x"):
                    pass
                previous = self.root / "previous"
                folder.rename(previous)
                folder.mkdir()
                for path in (config, new, copy):
                    name = Path(path).name
                    original = (previous / name).read_bytes()
                    (folder / name).write_bytes(original)
                    reopened = await sftp.realpath("//current/src/" + name)
                    self.assertNotEqual(path, reopened)
                    with self.assertRaises(asyncssh.SFTPError):
                        await sftp.open(path, "w")
                    (folder / "stage").write_text("edited")
                    with self.assertRaises(asyncssh.SFTPError):
                        await sftp.posix_rename("/src/stage", path)
                    self.assertEqual((folder / name).read_bytes(), original)
                    self.assertEqual((previous / name).read_bytes(), original)
                    await sftp.posix_rename("/src/stage", reopened)
                    self.assertEqual((folder / name).read_text(), "edited")
                with self.assertRaises(asyncssh.SFTPError):
                    await sftp.realpath("//current/../outside")

    async def test_full_directory_with_unsupported_entries(self):
        for index in range(510):
            (self.root / str(index)).touch()
        (self.root / "linked").symlink_to(self.root / "0")
        async with self.conn.start_sftp_client() as sftp:
            await sftp.mkdir("last")
            self.assertEqual(len(await sftp.listdir(".")), 511)
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.mkdir("overflow")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.open("overflow", "x")
            self.assertEqual(len(await sftp.listdir(".")), 511)
            temporary = ".zed-01234567-89ab-4cde-8123-456789abcdef"
            async with sftp.open(temporary, "x") as file:
                await file.write("saved")
                await file.chmod((self.root / "0").stat().st_mode & 0o777)
            await sftp.posix_rename(temporary, "0")
            async with sftp.open(temporary, "x") as file:
                await file.write("draft")
            await sftp.rename(temporary, "rescue")
            self.assertEqual((self.root / "rescue").read_text(), "draft")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.listdir(".")
            await sftp.remove("rescue")
            self.assertEqual(len(await sftp.listdir(".")), 511)

    async def test_tracked_document(self):
        target = self.root / "note"
        target.write_text("original")
        stage = self.root / "stage"
        stage.write_text("edited")
        tracked = 0x40  # UF_TRACKED

        def document_id():
            # Darwin attrlist with ATTR_CMN_DOCUMENT_ID and FSOPT_ATTR_CMN_EXTENDED.
            attributes = (ctypes.c_uint32 * 6)(5, 0x00100000)
            result = (ctypes.c_uint32 * 2)()
            with target.open("rb") as file:
                status = ctypes.CDLL(None).fgetattrlist(
                    file.fileno(), attributes, result, ctypes.sizeof(result), 0x20)
            self.assertEqual(status, 0)
            self.assertEqual(result[0], ctypes.sizeof(result))
            self.assertNotEqual(result[1], 0)
            return result[1]

        os.chflags(target, tracked | stat.UF_NODUMP)
        async with self.conn.start_sftp_client() as sftp:
            with self.assertRaisesRegex(asyncssh.SFTPFailure, "Enregistrer sous"):
                await sftp.posix_rename("stage", "note")
            self.assertEqual(target.read_text(), "original")
            os.chflags(target, tracked)
            original_id = document_id()
            self.assertEqual(target.stat().st_flags, tracked)
            await sftp.posix_rename("stage", "note")
            self.assertEqual(target.read_text(), "edited")
            self.assertEqual(target.stat().st_flags, tracked)
            self.assertEqual(document_id(), original_id)

    async def test_document_attributes(self):
        target = self.root / "note"
        target.write_text("original")
        tag = b"com.apple.metadata:_kMDItemUserTags"
        value = plistlib.dumps(["Work\n6"], fmt=plistlib.FMT_BINARY)
        libc = ctypes.CDLL(None, use_errno=True)
        with target.open("r+b") as file:
            self.assertEqual(libc.fsetxattr(file.fileno(), tag, value, len(value), 0, 0), 0)
        async with self.conn.start_sftp_client() as sftp:
            path = await sftp.realpath("//current/note")
            stage = await sftp.realpath("//current/.zed-01234567-89ab-4cde-8123-456789abcdef")
            async with sftp.open(stage, "x") as file:
                await file.write("unsafe")
                await file.chmod(target.stat().st_mode & 0o777)
            # A protected attribute can silently ignore writes on Darwin.
            with patch("mac_login.LIBC.fsetxattr", return_value=0):
                with self.assertRaisesRegex(asyncssh.SFTPFailure, "Enregistrer sous"):
                    await sftp.posix_rename(stage, path)
            self.assertEqual(target.read_text(), "original")
            await sftp.remove(stage)
            for text in ("original", "edited"):
                async with sftp.open(stage, "x") as file:
                    await file.write(text)
                    await file.chmod(target.stat().st_mode & 0o777)
                await sftp.posix_rename(stage, path)
                self.assertEqual(target.read_text(), text)
                with target.open("rb") as file:
                    buf = ctypes.create_string_buffer(len(value))
                    self.assertEqual(libc.fgetxattr(file.fileno(), tag, buf, len(buf), 0, 0), len(value))
                    self.assertEqual(buf.raw, value)

    async def test_large_resource_fork(self):
        target = self.root / "note"
        target.write_text("original")
        stage = self.root / "stage"
        stage.write_text("edited")
        fork = b"x" * (2 * 1024 * 1024 + 1)
        libc = ctypes.CDLL(None, use_errno=True)
        with target.open("r+b") as file:
            self.assertEqual(libc.fsetxattr(file.fileno(), b"com.apple.ResourceFork",
                                            fork, len(fork), 0, 0), 0)
        async with self.conn.start_sftp_client() as sftp:
            with self.assertRaisesRegex(asyncssh.SFTPFailure, "Enregistrer sous"):
                await sftp.posix_rename("stage", "note")
            self.assertEqual(target.read_text(), "original")
            self.assertEqual(stage.read_text(), "edited")
            await sftp.rename("stage", "copy")
            self.assertEqual((self.root / "copy").read_text(), "edited")

    async def test_read_only_document(self):
        target = self.root / "note"
        target.write_text("original")
        stage = self.root / "stage"
        stage.write_text("edited")
        async with self.conn.start_sftp_client() as sftp:
            path = await sftp.realpath("//current/note")
            target.chmod(0o444)
            self.assertEqual((await sftp.stat(path)).permissions & 0o777, 0o444)
            with self.assertRaisesRegex(asyncssh.SFTPPermissionDenied, "lecture seule"):
                await sftp.posix_rename("stage", path)
            self.assertEqual(target.read_text(), "original")
            self.assertEqual(target.stat().st_mode & 0o777, 0o444)
            await sftp.rename("stage", "copy")
            self.assertEqual((self.root / "copy").read_text(), "edited")

    async def test_project_operations(self):
        async with self.conn.start_sftp_client() as sftp:
            self.assertEqual(await sftp.realpath("."), "/")
            await sftp.mkdir("/src")
            async with sftp.open("/src/new", "x") as file:
                await file.write("é")
                await file.chmod(0o600)
            await sftp.rename("/src/new", "/src/file")
            (self.root / "src/new").write_text("replacement")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.rename("/src/new", "/src/file")
            self.assertEqual((self.root / "src/file").read_text(), "é")
            (self.root / "src/new").chmod(0o644)
            with self.assertRaisesRegex(asyncssh.SFTPFailure, "Enregistrer sous"):
                await sftp.posix_rename("/src/new", "/src/file")
            (self.root / "src/new").chmod(0o600)
            await sftp.posix_rename("/src/new", "/src/file")
            self.assertEqual(await sftp.listdir("src"), ["file"])
            async with sftp.open("src/file", "r") as file:
                self.assertEqual(await file.read(), "replacement")
            await sftp.remove("src/file")
            await sftp.rmdir("src")

    async def test_hardlink_before_truncation(self):
        original = self.root.parent / "outside"
        original.write_text("protected")
        os.link(original, self.root / "link")
        async with self.conn.start_sftp_client() as sftp:
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.open("link", "w")
        self.assertEqual(original.read_text(), "protected")

    async def test_isolation(self):
        outside=self.root.parent/"outside"
        outside.write_text("external")
        (self.root/"symbolic").symlink_to(outside)
        os.link(outside,self.root/"hardlink")
        async with self.conn.start_sftp_client() as sftp:
            for name in ("../outside","symbolic","hardlink"):
                with self.assertRaises(asyncssh.SFTPError):
                    await sftp.open(name,"r")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.symlink("file","new-link")
            async with sftp.open("main.rs","w") as f:
                await f.write("é 🦀")
            self.assertEqual((self.root/"main.rs").read_text(),"é 🦀")
            self.assertEqual(outside.read_text(),"external")

class ProjectTests(unittest.TestCase):
    def test_pairing_renewal_tracks_the_directory(self):
        with TemporaryDirectory() as folder:
            base = Path(folder)
            (base / "zed/crates/clock").mkdir(parents=True)
            with project_root(base, "duo") as root:
                original = project_id(root.lstat())
                (root / "edit").touch()
            with project_root(base, "duo") as root:
                self.assertEqual(project_id(root.lstat()), original)
                root.rename(base / "previous")
            with project_root(base, "duo") as root:
                self.assertNotEqual(project_id(root.lstat()), original)
                self.assertEqual(list(root.iterdir()), [])

    def test_simulator_arguments(self):
        with TemporaryDirectory() as folder:
            base = Path(folder)
            for arguments in (["qa", "extra"], ["other"], [""], ["../other"]):
                with self.assertRaises(SystemExit):
                    selected_device(base, arguments)
            primary = "AAAAAAAA-1111-2222-3333-444444444444"
            secondary = "BBBBBBBB-1111-2222-3333-444444444444"
            (base / "duo.id").write_text(primary + "\n")
            self.assertEqual(selected_device(base, []), ("duo", primary))
            self.assertEqual(selected_device(base, ["duo"]), ("duo", primary))
            with self.assertRaises(SystemExit):
                selected_device(base, ["qa"])
            for invalid in ("", "booted", "qa", primary, primary.lower(),
                            secondary.replace("-", ""), secondary + "\nbooted", " " + secondary):
                (base / "qa.id").write_text(invalid)
                with self.subTest(selector=invalid), self.assertRaises(SystemExit):
                    selected_device(base, ["qa"])
            (base / "qa.id").write_text(secondary.lower() + "\n")
            self.assertEqual(selected_device(base, ["qa"]), ("qa", secondary))
            for invalid in ("", "booted", secondary.lower()):
                (base / "duo.id").write_text(invalid)
                with self.assertRaises(SystemExit):
                    selected_device(base, ["qa"])
            (base / "duo.id").unlink()
            with self.assertRaises(SystemExit):
                selected_device(base, ["qa"])

    def test_disposable_qa_project(self):
        with TemporaryDirectory() as folder:
            base = Path(folder)
            (base / "logs").mkdir()
            (base / "zed/crates/clock").mkdir(parents=True)
            with project_root(base, "duo") as persistent:
                (persistent / "saved").write_text("keep")
            with self.assertRaises(RuntimeError):
                with project_root(base, "qa") as first:
                    (first / "test-uuid").mkdir()
                    raise RuntimeError("interrupted")
            self.assertFalse(first.exists())
            with project_root(base, "qa") as second:
                self.assertNotEqual(first, second)
                self.assertFalse((second / "test-uuid").exists())
            self.assertFalse(second.exists())
            self.assertEqual((persistent / "saved").read_text(), "keep")


class ImportTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.settings = self.home / ".config/zed/settings.json"
        self.settings.parent.mkdir(parents=True)
        self.destination = self.home / "imported.json"

    def test_empty_settings(self):
        for text in ("", "  ", "{}", "{ssh_connections: null}"):
            self.settings.write_text(text)
            self.assertEqual(profiles(self.home), [])

    def test_unreadable_ssh_config(self):
        self.settings.write_text('{ssh_connections:[{host:"build",projects:[{paths:["/code"]}]}]}')
        config = self.home / ".ssh/config"
        config.parent.mkdir()
        config.write_bytes(b"Host build\n HostName build.example\n User deploy\n Port 2222\n# \xff")
        with redirect_stderr(io.StringIO()) as warning:
            refresh(self.home, self.destination)
            self.assertFalse(self.destination.exists())
            self.destination.write_text("previous")
            refresh(self.home, self.destination)
        self.assertEqual(self.destination.read_text(), "previous")
        self.assertIn("incomplet", warning.getvalue())
        self.assertNotIn("build", warning.getvalue())

    def test_missing_ssh_config(self):
        self.settings.write_text('{ssh_connections:[{host:"build",projects:[{paths:["/code"]}]}]}')
        with patch("import_hosts.getpass.getuser", return_value="fallback"):
            refresh(self.home, self.destination)
        self.assertEqual(json.loads(self.destination.read_text()), [
            dict(label="build", host="build", user="fallback", port=22, root="/code")])

    def test_bad_source(self):
        (self.home / ".ssh").mkdir()
        (self.home / ".ssh/config").write_text("Host valid\n User bob")
        self.settings.write_text("{private-unfinished")
        with redirect_stderr(io.StringIO()) as warning:
            refresh(self.home, self.destination)
            self.assertEqual(json.loads(self.destination.read_text())[0]["host"], "valid")
            self.destination.write_text("previous")
            refresh(self.home, self.destination)
        self.assertEqual(self.destination.read_text(), "previous")
        self.assertIn("incomplet", warning.getvalue())
        self.assertNotIn("private", warning.getvalue())

    def test_mixed_profiles(self):
        self.settings.write_text("""{ssh_connections: [
            {host:"bad", username:5}, {host:"bad", nickname:3},
            {host:"bad", port:true}, {host:"bad", projects:"code"},
            {host:"first", username:"bob", projects:null},
            {host:"second", username:"bob", projects:[{paths:[1, "/code"]}]}
        ]}""")
        with redirect_stderr(io.StringIO()):
            refresh(self.home, self.destination)
        self.assertEqual([(entry["host"], entry["root"])
                          for entry in json.loads(self.destination.read_text())],
                         [("first", "."), ("second", "/code")])

    def test_connection_arguments(self):
        project = dict(host="private", username="bob", args=["-p", "2222"],
                       projects=[dict(paths=["/code"])])
        ordinary = dict(host="ordinary", username="alice", args=[], port=2200)
        override = dict(host="other", username="bob", args=["-oHostName=private"])
        self.settings.write_text(json.dumps(dict(ssh_connections=[project, ordinary, override])))
        with redirect_stderr(io.StringIO()) as warning:
            refresh(self.home, self.destination)
        self.assertIn("incomplet", warning.getvalue())
        self.assertNotIn("private", warning.getvalue())
        self.assertEqual(json.loads(self.destination.read_text()), [
            dict(label="ordinary", host="ordinary", user="alice", port=2200, root=".")])

        # A previous import may still point the project at port 22.
        self.settings.write_text(json.dumps(dict(ssh_connections=[project])))
        with redirect_stderr(io.StringIO()) as warning:
            refresh(self.home, self.destination)
        self.assertIn("incomplet", warning.getvalue())
        self.assertEqual(json.loads(self.destination.read_text()), [])

    def test_retired_project_with_invalid_sibling(self):
        project = dict(host="build", username="bob", projects=[dict(paths=["/code"])])
        self.settings.write_text(json.dumps(dict(ssh_connections=[project])))
        refresh(self.home, self.destination)
        self.assertEqual(json.loads(self.destination.read_text()), [
            dict(label="build", host="build", user="bob", port=22, root="/code")])

        project["args"] = ["-p", "2222"]
        invalid = dict(host="bad", username="alice", port=0)
        self.settings.write_text(json.dumps(dict(ssh_connections=[project, invalid])))
        with redirect_stderr(io.StringIO()) as warning:
            refresh(self.home, self.destination)
        self.assertIn("incomplet", warning.getvalue())
        self.assertEqual(json.loads(self.destination.read_text()), [])

    def test_unicode_project_siblings(self):
        self.settings.write_text(r"""{ssh_connections: [
            {host:"private", username:"bob", nickname:"Lab \ud83e\udd80",
             projects:[{paths:["/\ud800", "/good", "/\ud83e\udd80", "/\udc00", "/🦀"]}]},
            {host:"invalid", username:"bob", nickname:"\ud800"},
            {host:"next", username:"alice"}
        ]}""")
        with redirect_stderr(io.StringIO()) as warning:
            refresh(self.home, self.destination)
        self.assertIn("incomplet", warning.getvalue())
        self.assertNotIn("private", warning.getvalue())
        entries = json.loads(self.destination.read_text())
        self.assertEqual([(row["label"], row["root"]) for row in entries],
                         [("Lab 🦀", "/good"), ("Lab 🦀", "/🦀"), ("next", ".")])

    def test_unconditional_ssh_options(self):
        (self.home / ".ssh").mkdir()
        config = self.home / ".ssh/config"
        config.write_text(
            "User deploy\nPort=2222\nUser later\nHost build\n"
            " HostName build.example\n User local\n Port 3333\n"
            "Host *\n HostName ignored\nMatch all\n HostName ignored\nHost next\n")
        self.settings.write_text("""{ssh_connections: [
            {host:"build", projects:[{paths:["/code"]}]},
            {host:"build", username:"explicit", port:44},
            {host:"zed-only"}
        ]}""")
        self.assertEqual([(row["host"], row["user"], row["port"], row["root"])
                          for row in profiles(self.home)], [
            ("build.example", "deploy", 2222, "."),
            ("next", "deploy", 2222, "."),
            ("build.example", "deploy", 2222, "/code"),
            ("build.example", "explicit", 44, "."),
            ("zed-only", "deploy", 2222, "."),
        ])
        config.write_text("Host *\n User ignored\nMatch all\n Port 8888\nHost build\n")
        with patch("import_hosts.getpass.getuser", return_value="fallback"):
            first = profiles(self.home)[0]
        self.assertEqual((first["user"], first["port"]), ("fallback", 22))

    def test_metadata(self):
        with TemporaryDirectory() as home:
            folder=Path(home)
            (folder/".ssh").mkdir()
            (folder/".ssh/config").write_text(
                "Host dev dev2\n HostName example.test\n User bob\n Port 2222\n IdentityFile never-export\n"
                "Host *\n ProxyCommand never-execute\n")
            zed=folder/".config/zed"
            zed.mkdir(parents=True)
            (zed/"settings.json").write_text(
                '{// comment\n ssh_connections:[{host:"dev",projects:[{paths:["/code"]}]}]}')
            data=profiles(folder)
            self.assertEqual(len(data),3)
            self.assertEqual(data[-1],dict(label="dev",host="example.test",user="bob",port=2222,root="/code"))
            self.assertNotIn("never",str(data))

if __name__=="__main__":
    unittest.main()
