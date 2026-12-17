"""A fake of the bank's exchange-rate API, served over real HTTP on this
computer (fictional rates).

Tests and demonstrations use it in place of the bank. It follows the bank's
contract (see expense_app/rates.py) and can be told to fail in each of the
ways a real service can.
"""

import json
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RATES = json.loads(
    Path(__file__).with_name("bank_rates.json").read_text(encoding="utf-8")
)
TEST_KEY = "fake-bank-test-key"  # not a secret: only the fake accepts it


class FakeBank:
    def __init__(self) -> None:
        # date -> HTTP status to answer with instead of a rate
        self.fail: dict[str, int] = {}
        self.slow: dict[str, float] = {}  # date -> seconds to wait before answering
        self.garbled: set[str] = set()  # dates answered with a body that is not JSON
        self.stale: set[str] = set()  # dates answered with the previous day's rate
        # each request line and its headers
        self.received: list[tuple[str, dict[str, str]]] = []
        self.sent: list[tuple[int, bytes]] = []  # each status and body sent back

    def answer(self, path: str, authorization: str | None) -> tuple[int, bytes]:
        if authorization != f"Bearer {TEST_KEY}":
            return 401, _json({"error": "missing or invalid API key"})
        parts = path.strip("/").split("/")  # ["v1", "rates", "CAD", "2027-04-15"]
        if len(parts) != 4 or parts[:2] != ["v1", "rates"]:
            return 404, _json({"error": "no such resource"})
        currency, day = parts[2], parts[3]
        time.sleep(self.slow.get(day, 0))
        if day in self.fail:
            return self.fail[day], _json({"error": "service unavailable"})
        if day in self.garbled:
            return 200, b"<html><body>Down for maintenance</body></html>"
        if day in self.stale:
            day = (date.fromisoformat(day) - timedelta(days=1)).isoformat()
        rate = RATES.get(currency, {}).get(day)
        if rate is None:
            return 404, _json({"error": f"no {currency} rate for {day}"})
        return 200, _json({"currency": currency, "date": day, "usd_per_unit": rate})


def _json(data: dict[str, str]) -> bytes:
    return json.dumps(data).encode("utf-8")


@contextmanager
def running(bank: FakeBank) -> Iterator[str]:
    """Serve the fake on a free local port; yield its base URL; stop it afterward."""

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            bank.received.append((self.requestline, dict(self.headers)))
            status, body = bank.answer(self.path, self.headers.get("Authorization"))
            bank.sent.append((status, body))
            try:
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                if status == 401:  # RFC 9110: a 401 names the scheme to use
                    self.send_header("WWW-Authenticate", "Bearer")
                self.end_headers()
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass  # the client stopped waiting

        def log_message(self, *args: object) -> None:
            pass  # keep test output quiet

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    serve = threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True)
    serve.start()  # check for shutdown every 0.05 s, so tests stop quickly
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
