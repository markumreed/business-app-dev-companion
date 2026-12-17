"""The gateway returns the bank's exact rate or raises RateUnavailable; no guesses."""

import re
from datetime import date
from decimal import Decimal

import pytest
from ai_rate_client import ResilientRateClient
from expense_app.rates import BankRateClient, RateUnavailable
from fake_bank import TEST_KEY

APRIL_15 = date(2027, 4, 15)


def test_returns_the_published_rate_as_a_decimal(bank) -> None:
    _, url = bank
    rate = BankRateClient(url, TEST_KEY).rate_for("CAD", APRIL_15)
    assert (rate.currency, rate.on, rate.usd_per_unit) == (
        "CAD",
        APRIL_15,
        Decimal("0.7146"),
    )


def test_sends_the_key_as_a_bearer_token(bank) -> None:
    fake, url = bank
    BankRateClient(url, TEST_KEY).rate_for("EUR", APRIL_15)
    request_line, headers = fake.received[0]
    assert request_line == "GET /v1/rates/EUR/2027-04-15 HTTP/1.1"
    assert headers["Authorization"] == f"Bearer {TEST_KEY}"


@pytest.mark.parametrize(
    ("setup", "message"),
    [
        (lambda f: f.fail.update({"2027-04-15": 503}), "failed (HTTP 503)"),
        (lambda f: f.fail.update({"2027-04-15": 500}), "failed (HTTP 500)"),
        (lambda f: f.garbled.add("2027-04-15"), "not JSON"),
        (lambda f: f.stale.add("2027-04-15"), "the bank sent CAD on 2027-04-14"),
        (lambda f: f.slow.update({"2027-04-15": 1.0}), "within 0.2 s"),
    ],
    ids=["unavailable", "server error", "not JSON", "wrong date", "timeout"],
)
def test_every_failure_raises_rate_unavailable(bank, setup, message) -> None:
    fake, url = bank
    setup(fake)
    with pytest.raises(RateUnavailable, match=re.escape(message)):
        BankRateClient(url, TEST_KEY, timeout=0.2).rate_for("CAD", APRIL_15)


def test_wrong_key_and_missing_rate_are_explained(bank) -> None:
    _, url = bank
    with pytest.raises(RateUnavailable, match="check BANK_RATES_API_KEY"):
        BankRateClient(url, "expired-key").rate_for("CAD", APRIL_15)
    with pytest.raises(RateUnavailable, match="no CAD rate for 2027-05-03"):
        BankRateClient(url, TEST_KEY).rate_for("CAD", date(2027, 5, 3))


def test_a_failure_after_a_success_never_returns_the_earlier_rate(bank) -> None:
    fake, url = bank
    fake.fail["2027-04-15"] = 503
    client = BankRateClient(url, TEST_KEY)
    client.rate_for("CAD", date(2027, 4, 14))
    with pytest.raises(RateUnavailable):
        client.rate_for("CAD", APRIL_15)


def test_the_assistants_client_fails_that_test(bank) -> None:
    fake, url = bank
    fake.fail["2027-04-15"] = 503
    client = ResilientRateClient(url, TEST_KEY)
    client.rate_for("CAD", date(2027, 4, 14))
    rate = client.rate_for("CAD", APRIL_15)  # no exception: the failure is hidden
    # April 14's rate
    assert rate.on == APRIL_15 and rate.usd_per_unit == Decimal("0.7137")
