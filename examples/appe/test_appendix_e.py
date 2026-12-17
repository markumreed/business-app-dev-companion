"""Checks for Appendix E's claims."""

import json
import socket
import subprocess
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

import pytest
from client import call
from practice_api import KEY, VALIDATOR, Drafts, running

HERE = Path(__file__).parent
SCRIPTS = ["exchange", "methods", "statuses", "json_money"]
LINE = {
    "employee_id": "E-121",
    "category": "meals",
    "amount": "38.50",
    "currency": "USD",
}
AUTH = f"Bearer {KEY}"


def output(name: str) -> str:
    result = subprocess.run(
        [sys.executable, f"{name}.py"], cwd=HERE, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


@pytest.mark.parametrize("name", SCRIPTS)
def test_output_repeats_and_never_shows_the_key(name: str) -> None:
    first = output(name)
    assert first == output(name)
    assert KEY not in first and "127.0.0.1" not in first


@pytest.mark.parametrize(
    ("amount", "valid"),
    [
        ("38.50", True),
        ("0.00", True),
        ("38.5", False),
        ("-1.00", False),
        ("1e3", False),
    ],
)
def test_schema_accepts_only_two_decimal_places(amount: str, valid: bool) -> None:
    assert VALIDATOR.is_valid({**LINE, "amount": amount}) is valid


def test_get_is_safe_and_put_is_idempotent() -> None:
    drafts = Drafts()
    drafts.handle("POST", "/v1/drafts", AUTH, json.dumps(LINE).encode())
    before = json.dumps(drafts.lines)
    drafts.handle("GET", "/v1/drafts", AUTH, b"")
    assert json.dumps(drafts.lines) == before
    put = json.dumps({**LINE, "amount": "35.80"}).encode()
    drafts.handle("PUT", "/v1/drafts/D-001", AUTH, put)
    once = json.dumps(drafts.lines)
    drafts.handle("PUT", "/v1/drafts/D-001", AUTH, put)
    assert json.dumps(drafts.lines) == once


def test_post_twice_stores_two_drafts() -> None:
    drafts = Drafts()
    for _ in range(2):
        drafts.handle("POST", "/v1/drafts", AUTH, json.dumps(LINE).encode())
    assert sorted(drafts.lines) == ["D-001", "D-002"]


def test_patch_checks_the_whole_line_after_merging() -> None:
    drafts = Drafts()
    drafts.handle("POST", "/v1/drafts", AUTH, json.dumps(LINE).encode())
    status, body = drafts.handle("PATCH", "/v1/drafts/D-001", AUTH, b'{"amount": "x"}')
    assert status == 400 and drafts.lines["D-001"]["amount"] == "38.50"


def test_status_codes_in_order() -> None:
    codes = [
        line.split()[0]
        for line in output("statuses").splitlines()
        if line.startswith("  ") and not line.startswith("    ")
    ]
    assert codes == ["201", "200", "400", "401", "404"]


def test_a_401_names_the_scheme_to_use() -> None:
    """RFC 9110: a 401 must carry a WWW-Authenticate challenge."""
    with running(Drafts()) as base, pytest.raises(HTTPError) as refused:
        urlopen(base + "/v1/drafts")
    assert refused.value.code == 401
    assert refused.value.headers["WWW-Authenticate"] == "Bearer"


def test_content_length_is_the_body_length() -> None:
    text = output("exchange")
    response = text.split("as the client received it:\n")[1].splitlines()
    length = int(response[2].split(": ")[1])
    body = "\n".join(line[2:] for line in response[3:])
    assert len(body.encode("utf-8")) == length


def test_client_returns_error_statuses_but_raises_when_no_one_answers() -> None:
    with running(Drafts()) as url:
        assert call(url, "GET", "/v1/drafts/D-404")[0] == 404
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]  # closed again before the call: nothing listens
    with pytest.raises(URLError):
        call(f"http://127.0.0.1:{port}", "GET", "/v1/drafts")


def test_float_problem_and_decimal_fix() -> None:
    text = output("json_money")
    assert "0.30000000000000004" in text
    assert "parse_float=Decimal: 0.30" in text
