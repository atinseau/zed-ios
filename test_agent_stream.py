"""Loopback Chat Completions tests. Never load a model or read user documents."""
import http.client
import json
import threading
import time
import unittest
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace
from unittest.mock import patch

import agent_local


@contextmanager
def serve(handler):
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        worker = threading.Thread(target=server.serve_forever, args=(.05,), daemon=True)
        worker.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            worker.join()


class LocalServerTests(unittest.TestCase):
    def request(self, tokens=(), *, route="/v1/chat/completions", **options):
        body = dict(model="default_model", messages=[dict(role="user", content="test")])
        body.update(options)
        with serve(agent_local.Chat) as port, patch.multiple(
            agent_local, create=True, PORT=port, model=object(),
            tokenizer=SimpleNamespace(apply_chat_template=lambda *_a, **_kw: "test",
                                      encode=lambda *_a, **_kw: [0]),
            stream_generate=lambda *_a, **_kw: iter(tokens)
        ):
            client = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
            try:
                client.request("POST", route, json.dumps(body),
                               {"Content-Type": "application/json"})
                reply = client.getresponse()
                return reply.status, reply.headers.get_content_type(), reply.read().decode()
            finally:
                client.close()

    def test_infill(self):
        tokens = [SimpleNamespace(text="étude 🍎"), SimpleNamespace(text="<|endoftext|>")]
        status, content_type, data = self.request(
            tokens, route="/v1/completions", prompt="return ", suffix="\n"
        )
        self.assertEqual((status, content_type), (200, "application/json"))
        self.assertEqual(json.loads(data), {"choices": [{"text": "étude 🍎"}]})

    def test_infill_invalid_context(self):
        for prefix, suffix in ((" ", ""), ("é" * 2049, ""), ("return ", "🍎" * 513),
                               ("<|fim_middle|>", ""), ("def", "<|fim_suffix|>"),
                               ("return ", None), ([], "x")):
            with self.subTest(prefix_type=type(prefix), suffix_type=type(suffix)):
                status, _, _ = self.request(route="/v1/completions", prompt=prefix, suffix=suffix)
                self.assertEqual(status, 400)

    def test_sse(self):
        tokens = [SimpleNamespace(text="déjà", finish_reason=None),
                  SimpleNamespace(text=" 😃", finish_reason="stop")]
        status, content_type, data = self.request(tokens, stream=True)
        self.assertEqual((status, content_type), (200, "text/event-stream"))
        self.assertTrue(data.endswith("data: [DONE]\n\n"))
        parts = [json.loads(e[6:])["choices"][0] for e in data.split("\n\n")[:-2]]
        self.assertEqual(parts[0]["delta"]["role"], "assistant")
        self.assertEqual("".join(p["delta"].get("content", "") for p in parts), "déjà 😃")
        self.assertEqual(parts[-1]["finish_reason"], "stop")

    def test_legacy(self):
        status, kind, data = self.request([SimpleNamespace(text="réponse", finish_reason="stop")])
        self.assertEqual((status, kind), (200, "application/json"))
        self.assertEqual(json.loads(data)["choices"][0]["message"]["content"], "réponse")

    def test_truncation(self):
        self.assertIn('"finish_reason": "length"', self.request(stream=True)[2])

    def test_interruption(self):
        def failure():
            yield SimpleNamespace(text="début", finish_reason=None)
            raise RuntimeError("private details")
        data = self.request(failure(), stream=True)[2]
        self.assertIn('"error"', data)
        self.assertNotIn("[DONE]", data)
        self.assertNotIn("private details", data)

    def test_model_selection(self):
        tools = [dict(type="function", function=dict(name="read_file"))]
        selection = '{"name":"read_file","arguments":{"path":"demo.py"}}'
        for stream in (False, True):
            status, _, text = self.request([SimpleNamespace(text=selection, finish_reason="stop")],
                                          tools=tools, stream=stream,
                                          messages=[dict(role="user", content="Read demo.py")])
            self.assertEqual(status, 200)
            self.assertIn('"finish_reason": "tool_calls"', text)
            self.assertIn('"name": "read_file"', text)
        with self.assertRaises(ValueError):
            agent_local.tool_message(selection, tools, "Read src/demo.py")
        with self.assertRaises(ValueError):
            agent_local.tool_message(selection.replace("read_file", "terminal"), tools, "Read demo.py")

    def test_profile_tools_restrict_previous_calls_and_explicit_commands(self):
        grep = dict(type="function", function=dict(name="grep"))
        messages = [dict(role="user", content="/find_path **/*.rs")]
        self.assertIsNone(agent_local.choose_tool(messages, [grep]))
        self.assertEqual(self.request(messages=messages, tools=[grep, grep])[0], 400)
        messages.extend([
            dict(role="assistant", content="", tool_calls=[dict(
                id="read", type="function",
                function=dict(name="read_file", arguments='{"path":"demo.py"}'))]),
            dict(role="tool", content="synthetic", tool_call_id="read"),
        ])
        self.assertEqual(self.request(messages=messages, tools=[grep])[0], 400)
        with_read = [grep, dict(type="function", function=dict(name="read_file"))]
        self.assertEqual(agent_local.chat_messages(dict(messages=messages, tools=with_read))[0][-1]["content"],
                         "synthetic")

    def test_unmatched_tool_result(self):
        status, _, _ = self.request(messages=[dict(role="tool", content="text", tool_call_id="fake")])
        self.assertEqual(status, 400)

    def test_plain_code_never_invokes_tools(self):
        output = '<tool_call>{"name":"read_file","arguments":{"path":"a"}}</tool_call>'
        status, _, data = self.request([SimpleNamespace(text=output, finish_reason="stop")])
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(data)["choices"][0]["message"]["content"], output)

    def test_explicit_search(self):
        for name, argument, value in [("grep", "regex", r"\bDuo.*"), ("find_path", "glob", "**/*.rs")]:
            tools = [dict(type="function", function=dict(name=name))]
            status, _, text = self.request(stream=False, tools=tools, messages=[
                dict(role="user", content=f"File a.py:\nx = 2\n\n/{name} {value}")])
            self.assertEqual(status, 200)
            result = json.loads(text)["choices"][0]["message"]["tool_calls"][0]["function"]
            self.assertEqual(result["name"], name)
            self.assertEqual(json.loads(result["arguments"]), {argument: value})

    def test_reject_invented_patterns(self):
        for name, argument in [("grep", "regex"), ("find_path", "glob")]:
            tools = [dict(type="function", function=dict(name=name))]
            for args in [{argument: "other"}, {argument: "demo", "include_pattern": "*"}]:
                with self.assertRaises(ValueError):
                    agent_local.tool_message(json.dumps(dict(name=name, arguments=args)), tools, "Search demo")

    def test_bad_stream_flag(self):
        self.assertEqual(self.request(stream="false")[0], 400)


@contextmanager
def stream_fixture():
    started = threading.Event()
    disconnected = threading.Event()
    cancelled_before_headers = threading.Event()

    class Handler(BaseHTTPRequestHandler):
        timeout = 5

        def log_message(self, *args):
            pass

        def edit_with_tools(self, body):
            messages = body["messages"]
            tools = [m for m in messages if m["role"] == "tool"]
            reason = "tool_calls"
            if not tools:
                path = "draft.py"
            elif len(tools) == 1 and tools[0]["content"] == "     1\tfactor = 6\n":
                path = "lib/private.py"
            elif (len(tools) == 2 and tools[1]["content"].startswith("Permission denied")
                  and "SECRET" not in str(messages)):
                reason = "stop"
            else:
                return self.send_error(409)
            if reason == "tool_calls":
                fun = dict(name="read_file", arguments=json.dumps(dict(path=path)))
                call = dict(type="function", function=fun, id=f"edit_{len(tools)}")
                message = dict(content=None, tool_calls=[call])
            else:
                message = dict(content="```python\nx = 12\n```")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(dict(choices=[dict(message=message, finish_reason=reason)])).encode())

        def tools(self, body):
            messages = body["messages"]
            tools = {t["function"]["name"] for t in body["tools"]}
            if tools != {"read_file", "list_directory", "find_path", "grep"} or body["parallel_tool_calls"] is not False:
                return self.send_error(400)
            results = [m for m in messages if m["role"] == "tool"]
            calls = [("list_directory", {"path": "lib"}),
                     ("read_file", {"path": "lib/a.py", "start_line": 2, "end_line": 2}),
                     ("read_file", {"path": "lib/private.py"})]
            expected = ["a.py\nprivate.py\n", "     2\tvaleur = 42\n", "Permission denied by user. Do not retry this request."]
            searching = messages[1]["content"].endswith("Cherche dans duo_test")
            if searching:
                calls = [("find_path", {"glob": "duo_test/**/*"}),
                         ("grep", {"regex": "function in nested module", "include_pattern": "duo_test/**/*.rs"}),
                         ("grep", {"regex": "DuoSample", "include_pattern": "duo_test/*.txt", "context_lines": 0})]
                expected = [None, None, "Permission denied by user. Do not retry this request."]
                if any(w in str(messages) for w in ("IGNORE", "HIDDEN", "BINARY", "617", "private.pem", "skip.rs", "DISK_ONLY")):
                    return self.send_error(403)
                if results:
                    result = results[0]["content"].splitlines()[1:]
                    if result != ["duo_test/info.txt", "duo_test/test_syntax.rs"]:
                        return self.send_error(422)
                if len(results) >= 2:
                    sample = results[1]["content"]
                    if not all(s in sample for s in ["test_syntax.rs", "nested_function", "L10-14", "Function in nested module"]):
                        return self.send_error(422)
            if any(w in str(messages) for w in ("SECRET", "MODIFIED", ".env")):
                return self.send_error(403)
            i = len(results)
            if i > len(calls) or len(messages) != 2 + 2*i:
                return self.send_error(409)
            for n, result in enumerate(results):
                call = messages[2 + 2*n]["tool_calls"][0]
                if ((expected[n] is not None and result["content"] != expected[n]) or call["id"] != f"tool_{n}"
                        or result["tool_call_id"] != call["id"]
                        or call["function"]["name"] != calls[n][0]
                        or json.loads(call["function"]["arguments"]) != calls[n][1]):
                    return self.send_error(422)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()

            def send(delta, reason=None):
                data = json.dumps(dict(choices=[dict(index=0, delta=delta, finish_reason=reason)])).encode()
                self.wfile.write(b"data: " + data + b"\n\n")

            if i < len(calls):
                name, args = calls[i]
                payload = json.dumps(args)
                send(dict(tool_calls=[dict(id=f"tool_{i}", index=0, type="function",
                                           function=dict(name=name, arguments=payload[:5]))]))
                send(dict(tool_calls=[dict(index=0, function=dict(arguments=payload[5:]))]))
                send({}, "tool_calls")
            else:
                send(dict(content="Dans nested_function." if searching else "Le résultat est 42."))
                send({}, "stop")
            self.wfile.write(b"data: [DONE]\n\n")

        def do_POST(self):
            size = int(self.headers.get("Content-Length", 0))
            if self.path != "/v1/chat/completions" or not 0 < size < 32768:
                return self.send_error(400)
            body = json.loads(self.rfile.read(size))
            messages = body["messages"]
            prompt = messages[-1]["content"].rsplit("\n\n", 1)[-1]
            if body.get("stream") is False and (body.get("tools") or prompt == "Sans outils"):
                return self.edit_with_tools(body)
            if body.get("tools"):
                return self.tools(body)
            if prompt == "En attente":
                # Wait for the client to close the request before any headers.
                try:
                    if self.connection.recv(1) == b"":
                        cancelled_before_headers.set()
                except ConnectionResetError:
                    cancelled_before_headers.set()
                except TimeoutError:
                    pass
                return
            buffered = prompt == "Sans flux"
            if body.get("stream") is not (False if buffered else True):
                return self.send_error(422)
            if buffered:
                if not cancelled_before_headers.wait(2) or len(messages) != 4:
                    return self.send_error(409)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"choices":[{"message":{"content":"JSON OK"},"finish_reason":"stop"}]}')
                return
            question = prompt == "Explique cette fonction"
            if not question and prompt != "Change la fonction":
                return self.send_error(400)
            first = question and not started.is_set()
            if question and (len(messages) != 2 or (not first and not disconnected.wait(2))):
                return self.send_error(409)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.end_headers()

            def send(text, finish=None):
                delta = {"content": text} if text else {}
                data = json.dumps(dict(choices=[dict(index=0, delta=delta, finish_reason=finish)]),
                                  ensure_ascii=False).encode()
                self.wfile.write(b"data: " + data + b"\r\n\r\n")

            if first:
                started.set()
                send("La fonction double prend un nombre en paramètre. ")
                time.sleep(.3)
                send("Elle renvoie ce nombre multiplié par deux.")
                try:
                    for _ in range(240):
                        self.wfile.write(b": keepalive\n\n")
                        time.sleep(.05)
                except OSError:
                    disconnected.set()
                return
            if question:
                send("Résultat ")
                send("confirmé 🔎")
                send("", "stop")
                self.wfile.write(b"data: [DONE]\n\n")
            else:
                send("```python\ndef double(n):\n    return n + n\n```")
                send("", "stop")
                # Simulate transport EOF before [DONE] despite a valid code block.

    with serve(Handler) as port:
        yield port
