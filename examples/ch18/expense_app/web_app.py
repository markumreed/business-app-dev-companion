"""v1.7: the web entry point (fictional case). Each HTTP request becomes a call to a
page, made as the person whose session cookie came with it.

Waitress serves it in staging and production (serve.py); the tests call it directly,
as the function it is. It logs one line per request: method, address, status, and
milliseconds. Never a form value, a cookie, or a query string (v1.6's rule for logs).
"""

import logging
import re
import sqlite3
import time
import traceback
from collections.abc import Callable, Iterable, Mapping
from contextlib import closing
from datetime import UTC, datetime
from html import escape
from http import HTTPStatus
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import parse_qs

from . import accounts
from .approver_pages import queue_page, request_page
from .domain import company_today
from .limits import SignInLimiter
from .migrations import LATEST, schema_version
from .policy import PolicySchedule
from .rates import RateSource
from .storage import connect
from .web_pages import handle, page

VERSION = "1.7.1"
log = logging.getLogger("expense_app.requests")

ROUTES = {"/", "/health", "/sign-in", "/sign-out", "/expenses", "/requests"}
REQUEST = re.compile(r"/requests/(R-\d{4,})")
EMPLOYEE_ID = re.compile(r"E-\d{3}")
MAX_FORM = 10_000  # bytes; the longest form is far shorter
WRONG = "That employee ID and password don't match an account."
REFUSED = 403  # not 401, which must name an HTTP sign-in scheme; a form has none
HEADERS = [
    ("Cache-Control", "no-store"),  # pages hold personal data: never kept in a cache
    ("Content-Security-Policy", "frame-ancestors 'none'"),  # never inside a frame
    ("X-Content-Type-Options", "nosniff"),
]
Response = tuple[int, list[tuple[str, str]], str]


def create_app(
    database: Path,
    policies: PolicySchedule,
    rates: RateSource,
    public_url: str,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> Callable:
    limiter = SignInLimiter()

    def app(environ: dict, start_response: Callable) -> Iterable[bytes]:
        started = time.perf_counter()
        method, path = environ["REQUEST_METHOD"], environ.get("PATH_INFO", "/")
        try:
            status, headers, body = route(environ, method, path, clock())
        except Exception as error:  # the person gets a plain page; the log says where
            where = traceback.extract_tb(error.__traceback__)[-1]
            log.error(
                "%s at %s:%d",
                type(error).__name__,
                Path(where.filename).name,
                where.lineno,
            )
            status, headers = 500, []
            body = page("Something went wrong", "<p>Please try again later.</p>\n")
        known = path if path in ROUTES or REQUEST.fullmatch(path) else "(other)"
        elapsed = (time.perf_counter() - started) * 1000
        log.info("%s %s %d %.0f ms", method, known, status, elapsed)
        if not any(name == "Content-Type" for name, _ in headers):
            headers.append(("Content-Type", "text/html; charset=utf-8"))
        start_response(f"{status} {HTTPStatus(status).phrase}", headers + HEADERS)
        return [body.encode("utf-8")]

    def route(environ: dict, method: str, path: str, now: datetime) -> Response:
        if path == "/health":
            return health(database)
        if method not in ("GET", "POST"):
            return 405, [("Allow", "GET, POST")], page("Not allowed", "")
        if method == "POST" and cross_site(environ, public_url):
            log.warning("refused: a form from another site")
            return (
                403,
                [],
                page("Refused", "<p>Send this form from its own page.</p>\n"),
            )
        if int(environ.get("CONTENT_LENGTH") or 0) > MAX_FORM:
            return 413, [], page("Too long", "<p>That form is too long to send.</p>\n")
        form = read_form(environ) if method == "POST" else {}
        if path == "/sign-in":
            return sign_in(form, now) if method == "POST" else (200, [], sign_in_page())
        token = SimpleCookie(environ.get("HTTP_COOKIE", "")).get("session")
        with closing(connect(database)) as con:  # one connection for each request
            user = accounts.signed_in(con, token.value, now) if token else None
            if user is None:
                return 303, [("Location", "/sign-in")], ""
            if path == "/sign-out" and method == "POST":
                accounts.sign_out(con, token.value)
                return (
                    303,
                    [("Location", "/sign-in"), ("Set-Cookie", cookie("", 0))],
                    "",
                )
            if path in ("/", "/expenses"):
                today = company_today(now)  # v1.7.1: never the server's own date
                status, body = handle(form, con, policies, rates, user, today)
                return status, [], body
            if path == "/requests" and method == "GET":
                return 200, [], queue_page(con, user)
            if match := REQUEST.fullmatch(path):
                status, body = request_page(method, form, con, user, match[1], now)
                return status, [], body
        return 404, [], page("Not found", "<p>There is no page at this address.</p>\n")

    def sign_in(form: Mapping[str, str], now: datetime) -> Response:
        employee_id = form.get("employee_id", "").strip().upper()
        if not EMPLOYEE_ID.fullmatch(employee_id):  # also keeps the limiter small
            return REFUSED, [], sign_in_page(WRONG)
        if not limiter.begin(employee_id, now):  # checks in progress count too
            log.warning("refused: too many failed sign-ins for %s", employee_id)
            message = "Too many attempts for this ID. Try again in 15 minutes."
            return 429, [("Retry-After", "900")], sign_in_page(message)
        password = form.get("password", "")
        try:
            with closing(connect(database)) as con:
                token = accounts.sign_in(con, employee_id, password, now)
        except Exception:
            limiter.abandoned(employee_id)  # an error is not a wrong password
            raise
        if token is None:
            limiter.failed(employee_id, now)
            return REFUSED, [], sign_in_page(WRONG)
        limiter.succeeded(employee_id)
        seconds = int(accounts.SESSION.total_seconds())
        return (
            303,
            [("Location", "/expenses"), ("Set-Cookie", cookie(token, seconds))],
            "",
        )

    return app


def cross_site(environ: Mapping[str, str], public_url: str) -> bool:
    """OWASP's Fetch Metadata policy: refuse a form that another site could have sent.
    Browsers without the header are checked by Origin; a request with neither fails."""
    site = environ.get("HTTP_SEC_FETCH_SITE")
    if site is not None:
        return site not in ("same-origin", "none")
    return environ.get("HTTP_ORIGIN") != public_url


def cookie(token: str, seconds: int) -> str:
    # Secure: sent only over HTTPS. HttpOnly: no script on a page can read it.
    # SameSite=Lax: not sent with a form posted from another site.
    return f"session={token}; Max-Age={seconds}; Path=/; Secure; HttpOnly; SameSite=Lax"


def read_form(environ: dict) -> dict[str, str]:
    size = int(environ.get("CONTENT_LENGTH") or 0)
    text = environ["wsgi.input"].read(size).decode("utf-8", errors="replace")
    return {name: values[0] for name, values in parse_qs(text).items()}


def health(database: Path) -> Response:
    """For the container and IT's monitoring: can this process read its database, and
    is the database at the schema this version expects?"""
    try:
        with closing(sqlite3.connect(f"file:{database}?mode=ro", uri=True)) as con:
            con.execute("SELECT 1 FROM employees LIMIT 1")
            version = schema_version(con)
    except sqlite3.Error:
        version = None
    plain = [("Content-Type", "text/plain; charset=utf-8")]
    if version != LATEST:
        return (
            503,
            plain,
            f"unavailable: database schema {version}, expected {LATEST}\n",
        )
    return 200, plain, f"ok {VERSION} schema {version}\n"


def sign_in_page(message: str = "") -> str:
    note = f'<p class="error" role="alert">{escape(message)}</p>\n' if message else ""
    return page(
        "Sign in",
        f'{note}<form method="post" action="/sign-in">\n'
        '<label for="employee_id">Employee ID</label>\n'
        '<input id="employee_id" name="employee_id" autocomplete="username">\n'
        '<label for="password">Password</label>\n'
        '<input id="password" name="password" type="password" '
        'autocomplete="current-password">\n<button>Sign in</button>\n</form>\n',
    )
