"""One request to the fake bank's rate API and its response, as sent over HTTP."""

from datetime import date

from expense_app.rates import BankRateClient
from fake_bank import TEST_KEY, FakeBank, running

bank = FakeBank()
with running(bank) as url:
    rate = BankRateClient(url, TEST_KEY).rate_for("CAD", date(2027, 4, 15))

request_line, headers = bank.received[0]
print("Request sent by BankRateClient:")
print(f"  {request_line}")
print(f"  Accept: {headers['Accept']}")
print("  Authorization: Bearer ****  (the key itself is not printed)")
print(f"  User-Agent: {headers['User-Agent']}")
status, body = bank.sent[0]
print("Response from the bank's service:")
print(f"  status {status}")
print(f"  body   {body.decode()}")
print("What the service layer receives:")
print(f"  {rate!r}")
