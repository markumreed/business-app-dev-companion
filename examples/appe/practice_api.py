"""A practice API for draft expense lines, served over real HTTP on this computer
(Appendix E; Kestrel Ridge Outfitters, fictional).

Like Chapter 11's fake bank, it runs on a free local port, so the examples need no
network. A draft is checked against draft_line.schema.json before it is stored.
"""

import json
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from jsonschema import Draft202012Validator

SCHEMA = json.loads(Path(__file__).with_name("draft_line.schema.json").read_text())
VALIDATOR = Draft202012Validator(SCHEMA)
KEY = "practice-key-not-a-secret"  # only this practice server accepts it


class Drafts:
    """The server's state: draft lines by ID."""

    def __init__(self) -> None:
        self.lines: dict[str, dict] = {}
        self.issued = 0
        self.received: list[
            tuple[str, dict[str, str], bytes]
        ] = []  # line, headers, body

    def handle(self, method: str, path: str, auth: str | None, raw: bytes):
        """Answer one request: return (status, body as a dict)."""
        if auth != f"Bearer {KEY}":
            return 401, {"error": "missing or invalid API key"}
        parts = path.strip("/").split("/")  # ["v1", "drafts"] or ["v1", "drafts", ID]
        if parts[:2] != ["v1", "drafts"] or len(parts) > 3:
            return 404, {"error": "no such resource"}
        line_id = parts[2] if len(parts) == 3 else None
        if method == "GET":  # read: the list of drafts, or one draft
            if line_id is None:
                return 200, {"drafts": sorted(self.lines)}
            if line_id not in self.lines:
                return 404, {"error": f"no draft {line_id}"}
            return 200, self.lines[line_id]
        # write: POST /v1/drafts, or PUT or PATCH /v1/drafts/ID
        if (method == "POST") != (line_id is None):
            return 404, {"error": "no such resource"}
        if method == "PATCH" and line_id not in self.lines:
            return 404, {"error": f"no draft {line_id}"}
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            return 400, {"error": "the body is not JSON"}
        if method == "PATCH" and isinstance(body, dict):
            body = {**self.lines[line_id], **body}  # merge, then check the whole line
            del body["id"]
        problems = sorted(error.message for error in VALIDATOR.iter_errors(body))
        if problems:
            return 400, {"error": "invalid draft line", "problems": problems}
        if method == "POST":
            self.issued += 1
            line_id = f"D-{self.issued:03d}"
        status = 200 if line_id in self.lines else 201
        self.lines[line_id] = {"id": line_id, **body}
        return status, self.lines[line_id]


@contextmanager
def running(drafts: Drafts) -> Iterator[str]:
    """Serve on a free local port; yield the base URL; stop the server afterward."""

    class Handler(BaseHTTPRequestHandler):
        def answer(self) -> None:
            raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            drafts.received.append((self.requestline, dict(self.headers), raw))
            status, body = drafts.handle(
                self.command, self.path, self.headers.get("Authorization"), raw
            )
            data = json.dumps(body, indent=2).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            if status == 401:  # RFC 9110: a 401 names the scheme to use
                self.send_header("WWW-Authenticate", "Bearer")
            self.end_headers()
            self.wfile.write(data)

        do_GET = do_POST = do_PUT = do_PATCH = answer

        def log_message(self, *args: object) -> None:
            pass  # keep the output to what the examples print

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
