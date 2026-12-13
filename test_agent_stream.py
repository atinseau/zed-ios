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
    def request(self, tokens=(), **options):
        body = dict(model="default_model", messages=[dict(role="user", content="test")], **options)
        with serve(agent_local.Chat) as port, patch.multiple(
            agent_local, create=True, PORT=port, model=object(),
            tokenizer=SimpleNamespace(apply_chat_template=lambda *_a, **_kw: "test",
                                      encode=lambda *_a, **_kw: [0]),
            stream_generate=lambda *_a, **_kw: iter(tokens)
        ):
            client = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
            try:
                client.request("POST", "/v1/chat/completions", json.dumps(body),
                               {"Content-Type": "application/json"})
                reply = client.getresponse()
                return reply.status, reply.headers.get_content_type(), reply.read().decode()
            finally:
                client.close()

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

        def do_POST(self):
            size = int(self.headers.get("Content-Length", 0))
            if self.path != "/v1/chat/completions" or not 0 < size < 32768:
                return self.send_error(400)
            body = json.loads(self.rfile.read(size))
            messages = body["messages"]
            prompt = messages[-1]["content"].rsplit("\n\n", 1)[-1]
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
