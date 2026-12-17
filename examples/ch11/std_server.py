"""The web form served with the standard library's WSGI tools (fictional case).

A WSGI application is a function that receives the request as a dictionary and
calls start_response with the status and headers. Everything here is
presentation: the rules stay in the service layer, behind handle_submission.
"""

from collections.abc import Callable, Iterable
from pathlib import Path
from urllib.parse import parse_qs

from expense_app.domain import ExpensePolicy
from expense_app.rates import RateSource
from expense_app.storage import connect
from expense_app.web_form import handle_submission

WEB = Path(__file__).with_name("web")
STATUS = {200: "200 OK", 201: "201 Created", 400: "400 Bad Request"}
STATUS |= {404: "404 Not Found", 503: "503 Service Unavailable"}
PAGE = WEB / "expense_form.html"


def create_app(database: Path, policy: ExpensePolicy, rates: RateSource) -> Callable:
    def app(environ: dict, start_response: Callable) -> Iterable[bytes]:
        method, path = environ["REQUEST_METHOD"], environ["PATH_INFO"]
        if method == "GET" and path == "/":
            kind = "text/html; charset=utf-8"
            return reply(start_response, 200, kind, PAGE.read_bytes())
        if method == "POST" and path == "/submit":
            size = int(environ.get("CONTENT_LENGTH") or 0)
            body = environ["wsgi.input"].read(size).decode("utf-8")
            fields = parse_qs(body, keep_blank_values=True)
            form = {name: values[0] for name, values in fields.items()}
            con = connect(database)
            try:
                status, message = handle_submission(form, con, policy, rates)
            finally:
                con.close()
            return reply(start_response, status, "text/plain; charset=utf-8", message)
        return reply(start_response, 404, "text/plain; charset=utf-8", "Not found")

    return app


def reply(start_response: Callable, status: int, kind: str, body: str | bytes) -> list:
    data = body.encode("utf-8") if isinstance(body, str) else body
    start_response(STATUS[status], [("Content-Type", kind)])
    return [data]
