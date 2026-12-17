"""Rule 7.7 before 7.2: convert at the bank's rate for the date, then apply rules."""

from datetime import date
from decimal import Decimal

import pytest
from expense_app.rates import BankRateClient, RateUnavailable
from expense_app.services import Rejected, submit_expense
from expense_app.storage import get_conversion
from fake_bank import TEST_KEY

D = Decimal


def submit(con, policy, url, on: date, amount: str, currency: str = "CAD"):
    rates = BankRateClient(url, TEST_KEY)
    return submit_expense(
        con, policy, rates, "E-117", on, "lodging", D(amount), currency=currency
    )


def count(con, table: str) -> int:
    return con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


@pytest.mark.parametrize(
    ("on", "total_usd", "needs_approval"),
    [(date(2027, 4, 15), D("500.22"), True), (date(2027, 4, 14), D("499.59"), False)],
)
def test_the_rate_for_the_expense_date_decides(
    con, policy, bank, on, total_usd, needs_approval
):
    result = submit(con, policy, bank[1], on, "700.00")
    assert result.total_usd == total_usd
    assert (result.request is not None) is needs_approval


def test_usd_lines_need_no_rate(con, policy, bank) -> None:
    fake, url = bank
    result = submit(con, policy, url, date(2027, 4, 15), "500.00", currency="USD")
    assert result.rate is None and result.request is not None
    assert fake.received == []  # the bank was not asked


def test_conversion_is_stored_as_evidence(con, policy, bank) -> None:
    result = submit(con, policy, bank[1], date(2027, 4, 15), "700.00")
    stored = get_conversion(con, result.expense.expense_id)
    assert stored == (D("0.7146"), "2027-04-15", D("500.22"))


def test_nothing_is_stored_when_no_rate_is_available(con, policy, bank) -> None:
    fake, url = bank
    fake.fail["2027-04-15"] = 503
    before = [count(con, t) for t in ("expenses", "conversions", "approval_requests")]
    with pytest.raises(RateUnavailable):
        submit(con, policy, url, date(2027, 4, 15), "700.00")
    assert [
        count(con, t) for t in ("expenses", "conversions", "approval_requests")
    ] == before


def test_bad_input_is_rejected_in_business_terms(con, policy, bank) -> None:
    with pytest.raises(Rejected, match="unknown employee"):
        submit_expense(
            con, policy, None, "E-999", date(2027, 4, 15), "lodging", D("10.00")
        )
    with pytest.raises(Rejected, match="ISO 4217"):
        submit(con, policy, bank[1], date(2027, 4, 15), "10.00", currency="cad")
