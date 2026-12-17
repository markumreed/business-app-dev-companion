"""A fake model server for tests and demonstrations, served over real HTTP on this
computer. It answers Chat Completions requests with replies set in advance, which
are constructed teaching examples, not model output, and can fail on request.
"""

import json
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TEST_KEY = "fake-model-test-key"  # not a secret: only the fake accepts it


class FakeModel:
    def __init__(self, sentences: list[str] | None = None) -> None:
        self.sentences = sentences or ["A constructed sentence."]
        self.status = 200  # answer with this status instead of a reply
        self.slow = 0.0  # seconds to wait before answering
        self.prose = False  # answer with text that is not the agreed JSON
        self.key = ""  # when set, refuse requests without this bearer key
        self.received: list[tuple[dict, str | None]] = []  # each body and key header

    def answer(self, body: dict, authorization: str | None) -> tuple[int, dict]:
        self.received.append((body, authorization))
        time.sleep(self.slow)
        if self.key and authorization != f"Bearer {self.key}":
            return 401, {"error": "missing or invalid API key"}
        if self.status != 200:
            return self.status, {"error": "the model is overloaded"}
        content = (
            "Sure! Here is an explanation for the manager."
            if self.prose
            else json.dumps({"sentences": self.sentences})
        )
        return 200, {
            "choices": [{"message": {"role": "assistant", "content": content}}],
            "usage": {"prompt_tokens": 300, "completion_tokens": 50},
        }


@contextmanager
def running(model: FakeModel) -> Iterator[str]:
    """Serve the fake on a free local port; yield its base URL; stop it afterward."""

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or b"{}")
            status, reply = model.answer(body, self.headers.get("Authorization"))
            try:
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                if status == 401:  # RFC 9110: a 401 names the scheme to use
                    self.send_header("WWW-Authenticate", "Bearer")
                self.end_headers()
                self.wfile.write(json.dumps(reply).encode("utf-8"))
            except (BrokenPipeError, ConnectionResetError):
                pass  # the client stopped waiting

        def log_message(self, *args: object) -> None:
            pass  # keep test output quiet

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    serve = threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True)
    serve.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/v1"
    finally:
        server.shutdown()
        server.server_close()
