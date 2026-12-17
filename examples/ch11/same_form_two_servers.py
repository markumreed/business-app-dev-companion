"""The same form, sent over real HTTP to the standard-library server and to the
Flask server (fictional case).

Each server gets its own copy of the synthetic database, so their answers can be
compared line for line. Flask's application is a WSGI application too, so one
standard-library server runs both.
"""

import tempfile
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from importlib.metadata import version
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen
from wsgiref.simple_server import WSGIRequestHandler, make_server

import flask_server
import std_server
from expense_app.policy_source import load_policy
from expense_app.rates import BankRateClient
from expense_app.storage import connect, load_datasets
from fake_bank import TEST_KEY, FakeBank, running

HERE = Path(__file__).parent
HOTEL = {  # Mei's Calgary hotel, typed into the form instead of arriving by card
    "employee": "E-117",
    "date": "2027-04-15",
    "category": "lodging",
    "currency": "CAD",
    "amount": "642.20",
    "tax": "57.80",
    "tip": "",
    "description": "Hotel, Calgary, two nights",
}


class Quiet(WSGIRequestHandler):
    def log_message(self, *args: object) -> None:  # no request log on the screen
        pass


@contextmanager
def serving(app: Callable) -> Iterator[str]:
    server = make_server("127.0.0.1", 0, app, handler_class=Quiet)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()


def fetch(url: str, form: dict[str, str] | None = None) -> tuple[int, str, str]:
    data = urlencode(form).encode("utf-8") if form is not None else None
    try:
        with urlopen(url, data=data, timeout=5) as response:
            body = response.read().decode("utf-8")
            return response.status, response.headers["Content-Type"], body
    except HTTPError as error:
        body = error.read().decode("utf-8")
        return error.code, error.headers["Content-Type"], body


def exchange(base: str) -> list[str]:
    status, kind, page = fetch(f"{base}/")
    fields = page.count(" name=")
    lines = [f"  GET  /         {status}  {kind}  (a form with {fields} fields)"]
    for form in (HOTEL, HOTEL | {"date": "4/15/2027"}):
        status, _, message = fetch(f"{base}/submit", form)
        lines.append(f"  POST /submit   {status}  {message}")
    return lines


def main() -> None:
    policy = load_policy(HERE / "policy.json")
    bank = FakeBank()
    with running(bank) as bank_url, tempfile.TemporaryDirectory() as folder:
        rates = BankRateClient(bank_url, TEST_KEY)
        servers = {
            "Standard library (wsgiref)": std_server,
            f"Flask {version('flask')}": flask_server,
        }
        for number, (name, module) in enumerate(servers.items()):
            database = Path(folder) / f"expenses{number}.db"
            con = connect(database)
            load_datasets(con, HERE.parents[1] / "datasets")
            con.close()
            with serving(module.create_app(database, policy, rates)) as base:
                print(name)
                print("\n".join(exchange(base)))


if __name__ == "__main__":
    main()
