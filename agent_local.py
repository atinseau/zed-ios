"""Small single-model companion for the iOS simulator on Apple Silicon."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from huggingface_hub import snapshot_download
from mlx_lm import load, stream_generate

MODEL = "mlx-community/Qwen2.5-Coder-0.5B-Instruct-4bit"
REVISION = "6b16732e5af5cd9bd600186ad59fa618867ef7a4"
PORT = 18517


def model_path():
    root = Path(os.environ["HF_HOME"]) / REVISION
    ready = root / ".ready"
    if not ready.exists():
        snapshot_download(MODEL, revision=REVISION, local_dir=root,
                          allow_patterns=["*.json", "*.safetensors", "*.txt", "*.jinja"])
        ready.touch()
    return root


class Chat(BaseHTTPRequestHandler):
    timeout = 8

    def log_message(self, *args):
        # Never log a project filename or text from a request.
        pass

    def do_POST(self):
        if (self.path != "/v1/chat/completions" or self.headers.get("Origin")
                or self.headers.get("Host") != f"127.0.0.1:{PORT}"
                or self.headers.get_content_type() != "application/json"):
            self.send_error(403)
            return
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 256 * 1024:
                self.send_error(413)
                return
            body = json.loads(self.rfile.read(size))
            if body["model"] not in ("default_model", MODEL):
                self.send_error(404)
                return
            turns = body["messages"]
            if not isinstance(turns, list) or not 1 <= len(turns) <= 10:
                raise ValueError()
            messages = []
            for turn in turns:
                role, content = turn["role"], turn["content"]
                if role not in ("user", "system", "assistant") or not isinstance(content, str):
                    raise ValueError()
                messages.append(dict(role=role, content=content))
        except (ValueError, KeyError, TypeError, RecursionError):
            self.send_error(400)
            return
        try:
            prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            tokens = tokenizer.encode(prompt, add_special_tokens=False)
            if len(tokens) > 12288:
                self.send_error(413)
                return
            answer = []
            finish = "length"
            for item in stream_generate(model, tokenizer, tokens, max_tokens=2048):
                answer.append(item.text)
                if item.finish_reason:
                    finish = item.finish_reason
            choice = dict(message=dict(role="assistant", content="".join(answer)), finish_reason=finish)
            data = json.dumps(dict(choices=[choice]), ensure_ascii=False).encode()
        except (ValueError, RuntimeError, TypeError):
            self.send_error(500)
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", PORT), Chat) as server:
        model, tokenizer = load(model_path())
        print(f"Agent local prêt · http://127.0.0.1:{PORT}/v1/chat/completions · Ctrl+C pour arrêter", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
