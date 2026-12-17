"""v1.7's web entry point as tests: sessions, forms from other sites, sign-in limits,
the approver's pages, the log, errors, and the health check (fictional case).

Oracles: OWASP's Fetch Metadata policy for forms from other sites; OWASP Top 10:2025
A07 (limit failed sign-ins); v1.6's rule for logs (IDs, counts, and timings only); the
access rules of June 16; Renée Okafor's July 8 decision (dates at headquarters).
"""

import io
import logging
import re
import sqlite3
import threading
import time
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from urllib.parse import urlencode
from wsgiref.util import setup_testing_defaults

import pytest
from expense_app import accounts, web_app
from expense_app.services import submit_expense
from expense_app.storage import get_expense, get_request
from expense_app.web_app import create_app

URL = "https://expenses.kestrelridge.example"
SAME = {"HTTP_SEC_FETCH_SITE": "same-origin"}
PASSWORDS = {"E-117": "mei-pilot-2027", "E-103": "aisha-pilot-2027"}


class Clock:
    def __init__(self) -> None:
        self.now = datetime(2027, 7, 7, 15, 0, tzinfo=UTC)  # 9:00 a.m. at headquarters

    def __call__(self) -> datetime:
        return self.now


@pytest.fixture
def clock() -> Clock:
    return Clock()


@pytest.fixture
def app(db_path, con, policy, published_rates, clock):
    for employee_id, password in PASSWORDS.items():
        accounts.set_password(con, employee_id, password)
    return create_app(db_path, policy, published_rates, URL, clock)


def call(app, method, path, form=None, cookie="", **headers):
    """One request, as a browser on the expense site would send it."""
    body = urlencode(form or {}).encode()
    environ = {"REQUEST_METHOD": method, "PATH_INFO": path, "HTTP_COOKIE": cookie}
    environ |= {"CONTENT_LENGTH": str(len(body)), "wsgi.input": io.BytesIO(body)}
    environ |= headers
    setup_testing_defaults(environ)
    answer = {}

    def start_response(status, response_headers):
        answer["status"], answer["headers"] = int(status[:3]), response_headers

    text = b"".join(app(environ, start_response)).decode()
    return answer["status"], dict(answer["headers"]), text


def sign_in(app, employee_id="E-117", password=None) -> str:
    form = {"employee_id": employee_id, "password": password or PASSWORDS[employee_id]}
    status, headers, _ = call(app, "POST", "/sign-in", form, **SAME)
    assert status == 303, status
    return headers["Set-Cookie"].split(";")[0]  # "session=..."


def test_the_session_cookie_goes_only_over_https_and_no_script_reads_it(app):
    status, headers, _ = call(app, "POST", "/sign-in", {
        "employee_id": "E-117", "password": PASSWORDS["E-117"]}, **SAME)  # fmt: skip
    assert status == 303 and headers["Location"] == "/expenses"
    attributes = headers["Set-Cookie"].split("; ")[1:]
    assert attributes == [
        "Max-Age=43200",
        "Path=/",
        "Secure",
        "HttpOnly",
        "SameSite=Lax",
    ]
    status, _, page = call(app, "GET", "/expenses", cookie=headers["Set-Cookie"])
    assert status == 200 and "Date of the expense" in page


@pytest.mark.parametrize("path", ["/", "/expenses", "/requests", "/requests/R-0001"])
def test_without_a_session_every_page_sends_you_to_sign_in(app, path):
    status, headers, _ = call(app, "GET", path)
    assert status == 303 and headers["Location"] == "/sign-in"


@pytest.mark.parametrize(
    "headers, refused",
    [
        ({"HTTP_SEC_FETCH_SITE": "cross-site"}, True),
        ({"HTTP_SEC_FETCH_SITE": "same-site"}, True),  # a sibling site isn't trusted
        ({"HTTP_SEC_FETCH_SITE": "same-origin"}, False),
        ({"HTTP_ORIGIN": "https://elsewhere.example"}, True),  # an older browser
        ({"HTTP_ORIGIN": URL}, False),
        ({}, True),  # neither header: refused
    ],
)
def test_a_form_from_another_site_is_refused_before_anything_runs(
    app, headers, refused
):
    form = {"employee_id": "E-117", "password": PASSWORDS["E-117"]}
    status, _, _ = call(app, "POST", "/sign-in", form, **headers)
    assert (status == 403) is refused


def test_after_five_failures_even_the_right_password_waits(app, clock):
    for _ in range(5):
        status, _, page = call(app, "POST", "/sign-in", {
            "employee_id": "E-117", "password": "guess"}, **SAME)  # fmt: skip
        assert status == 403 and "don&#x27;t match an account" in page
    right = {"employee_id": "E-117", "password": PASSWORDS["E-117"]}
    status, headers, _ = call(app, "POST", "/sign-in", right, **SAME)
    assert status == 429 and headers["Retry-After"] == "900"
    clock.now += timedelta(minutes=15)
    assert call(app, "POST", "/sign-in", right, **SAME)[0] == 303
    aisha = {"employee_id": "E-103", "password": PASSWORDS["E-103"]}
    assert call(app, "POST", "/sign-in", aisha, **SAME)[0] == 303  # never held up


def test_guesses_sent_at_once_cannot_get_past_the_limit(app, monkeypatch):
    """A password check takes about 0.2 s and the server has eight threads: eight
    guesses sent together must not all be checked before the first one fails."""
    checking, release = [], threading.Event()

    def slow_wrong_password(con, employee_id, password, now):
        checking.append(employee_id)
        release.wait(timeout=10)  # held, as scrypt would hold it
        return None

    monkeypatch.setattr(accounts, "sign_in", slow_wrong_password)
    wrong = {"employee_id": "E-117", "password": "guess"}
    statuses = []

    def guess():
        statuses.append(call(app, "POST", "/sign-in", wrong, **SAME)[0])

    threads = [threading.Thread(target=guess) for _ in range(8)]
    for thread in threads:
        thread.start()
    deadline = time.monotonic() + 10
    while len(checking) + len(statuses) < 8 and time.monotonic() < deadline:
        time.sleep(0.01)
    release.set()
    for thread in threads:
        thread.join()
    assert len(checking) == 5
    assert sorted(statuses) == [403] * 5 + [429] * 3


def test_an_error_while_checking_is_not_a_failed_sign_in(app, monkeypatch):
    real = accounts.sign_in

    def broken(*args):
        raise sqlite3.OperationalError("database is locked")

    monkeypatch.setattr(accounts, "sign_in", broken)
    wrong = {"employee_id": "E-117", "password": "guess"}
    for _ in range(5):
        assert call(app, "POST", "/sign-in", wrong, **SAME)[0] == 500
    monkeypatch.setattr(accounts, "sign_in", real)
    sign_in(app)  # five errors held nothing, and counted no failures


@pytest.fixture
def meis_hotel(con, policy, published_rates) -> str:
    """Mei's $600.00 hotel, waiting for Aisha Rahman."""
    s = submit_expense(
        con, policy, published_rates, "E-117", date(2027, 7, 1), "lodging",
        Decimal("600.00"), submitted=date(2027, 7, 6),
    )  # fmt: skip
    return s.request.request_id


def test_an_approver_decides_a_waiting_request_on_its_page(app, con, meis_hotel):
    aisha = sign_in(app, "E-103")
    _, _, queue = call(app, "GET", "/requests", cookie=aisha)
    assert f'<a href="/requests/{meis_hotel}">' in queue
    status, _, page = call(app, "GET", f"/requests/{meis_hotel}", cookie=aisha)
    assert status == 200 and "Mei Chen" in page and 'value="approve"' in page
    decision = {"decision": "approve", "note": "Trade show"}
    status, _, page = call(app, "POST", f"/requests/{meis_hotel}", decision,
                           cookie=aisha, **SAME)  # fmt: skip
    assert status == 200 and "<dd>approved</dd>" in page and "Approve<" not in page
    assert get_request(con, meis_hotel).approver_id == "E-103"
    assert "No requests are waiting" in call(app, "GET", "/requests", cookie=aisha)[2]


def test_a_missing_request_and_an_unreadable_one_look_the_same(app, meis_hotel, con):
    accounts.set_password(con, "E-114", "jun-pilot-2027")  # Jun: not Mei's manager
    jun = sign_in(app, "E-114", "jun-pilot-2027")
    status, _, theirs = call(app, "GET", f"/requests/{meis_hotel}", cookie=jun)
    missing = call(app, "GET", "/requests/R-9999", cookie=jun)
    assert status == missing[0] == 404
    assert theirs.replace(meis_hotel, "R-9999") == missing[2]


def test_the_log_holds_the_address_status_and_time_never_what_was_typed(app, caplog):
    caplog.set_level(logging.INFO, logger="expense_app.requests")
    mei = sign_in(app)
    line = {"action": "check", "date": "2027-07-06", "category": "meals",
            "total": "42.00", "description": "Personal Visa ending 0219"}  # fmt: skip
    call(app, "POST", "/expenses", line, cookie=mei, **SAME)
    call(app, "GET", "/Mei-Chen-0219")
    logged = [r.getMessage() for r in caplog.records]
    assert logged[0].startswith("POST /sign-in 303 ") and logged[0].endswith(" ms")
    assert logged[1].startswith("POST /expenses 200 ")
    assert logged[2].startswith("GET (other) 303 ")  # unknown, and not signed in
    for secret in ("0219", "Visa", "Mei", PASSWORDS["E-117"], mei.split("=")[1]):
        assert all(secret not in message for message in logged)


def test_an_unexpected_error_shows_a_plain_page_and_logs_where(
    app, monkeypatch, caplog
):
    def broken(*args):
        raise KeyError("Mei Chen")

    monkeypatch.setattr(web_app, "handle", broken)
    status, _, page = call(app, "GET", "/expenses", cookie=sign_in(app))
    assert status == 500 and "Please try again later" in page and "Mei" not in page
    [where] = [r.getMessage() for r in caplog.records if r.levelno == logging.ERROR]
    assert where.startswith("KeyError at test_web_app.py:") and "Mei" not in where


def test_health_reports_the_version_and_the_schema(app):
    assert call(app, "GET", "/health") == (
        200, {"Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store",
        "Content-Security-Policy": "frame-ancestors 'none'",
        "X-Content-Type-Options": "nosniff"}, "ok 1.7.1 schema 3\n")  # fmt: skip


def test_health_fails_on_a_database_the_version_doesnt_expect(tmp_path, policy):
    old = tmp_path / "old.db"
    sqlite3.connect(old).execute(
        "CREATE TABLE employees (employee_id TEXT)"
    ).connection.close()
    gone = tmp_path / "gone.db"
    for database in (old, gone):
        status, _, text = call(
            create_app(database, policy, None, URL), "GET", "/health"
        )
        assert status == 503 and text.startswith("unavailable")
    assert not gone.exists()  # the check never creates an empty database


def test_an_evening_line_is_dated_by_the_company_calendar(app, con, clock):
    """Defect of July 7 (v1.7.0): at 6:40 p.m. at headquarters, the server's clock
    (UTC) said July 8, so a line dated July 8 was accepted and dated as submitted
    July 8. Fixed in v1.7.1."""
    clock.now = datetime(2027, 7, 8, 0, 40, tzinfo=UTC)
    mei = sign_in(app)
    line = {"action": "submit", "category": "meals", "total": "42.00"}
    status, _, _ = call(app, "POST", "/expenses", {**line, "date": "2027-07-08"},
                        cookie=mei, **SAME)  # fmt: skip
    assert status == 400
    status, _, page = call(app, "POST", "/expenses", {**line, "date": "2027-07-07"},
                           cookie=mei, **SAME)  # fmt: skip
    assert status == 201
    saved = re.search(r"Saved (X-\d+):", page)[1]
    assert get_expense(con, saved).submitted_date == date(2027, 7, 7)


def test_a_form_too_long_to_be_real_is_refused_unread(app):
    status, _, _ = call(app, "POST", "/sign-in", {"password": "x" * 20_000}, **SAME)
    assert status == 413
