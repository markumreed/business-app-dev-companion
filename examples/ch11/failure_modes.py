"""How BankRateClient answers when the bank's service fails in each way (fictional)."""

import socket
from datetime import date

from expense_app.rates import BankRateClient, RateUnavailable
from fake_bank import TEST_KEY, FakeBank, running

APRIL_15 = date(2027, 4, 15)


def unused_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def attempt(label: str, client: BankRateClient, on: date = APRIL_15) -> None:
    try:
        result = f"rate {client.rate_for('CAD', on).usd_per_unit}"
    except RateUnavailable as error:
        result = f"RateUnavailable: {error}"
    print(f"{label}\n    {result}")


bank = FakeBank()
bank.fail["2027-04-16"] = 503
bank.slow["2027-04-19"] = 1.0
bank.garbled.add("2027-04-20")
bank.stale.add("2027-04-21")
with running(bank) as url:
    client = BankRateClient(url, TEST_KEY, timeout=0.25)
    attempt("rate published", client)
    attempt("wrong API key", BankRateClient(url, "expired-key"))
    attempt("no rate for the date", client, date(2027, 5, 3))
    attempt("service down", client, date(2027, 4, 16))
    attempt("too slow", client, date(2027, 4, 19))
    attempt("answer not JSON", client, date(2027, 4, 20))
    attempt("answer for another day", client, date(2027, 4, 21))
attempt(
    "nobody listening", BankRateClient(f"http://127.0.0.1:{unused_port()}", TEST_KEY)
)
