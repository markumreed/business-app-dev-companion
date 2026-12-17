"""Properties that must hold for every amount, checked on 500 seeded
random amounts (v1.2).

A preview of property-based testing: a library such as Hypothesis chooses the
inputs itself. Here the inputs come from a fixed seed, so every run checks
the same 500 amounts.
"""

import random
from datetime import date
from decimal import Decimal

import pytest
from expense_app.domain import Employee, Expense, Rate, usd_total

SEEDED = random.Random(2027)
AMOUNTS = sorted({Decimal(SEEDED.randrange(1, 200_000)) / 100 for _ in range(500)})
MEI = Employee("E-117", "Mei Chen", "employee", "E-103", "West")
APR_12 = date(2027, 4, 12)


def lodging(amount: Decimal, currency: str = "USD") -> Expense:
    return Expense("X-1", "E-117", APR_12, "lodging", amount, currency=currency)


def test_once_a_line_needs_approval_every_larger_line_does(policy) -> None:
    rules = policy.in_effect_on(APR_12)
    needs = [rules.requires_approval(lodging(a), MEI, a) for a in AMOUNTS]
    assert needs == sorted(needs)  # all the False results come before all the True ones


def test_conversion_is_never_off_by_more_than_half_a_cent(published_rates) -> None:
    rate = published_rates.rate_for("CAD", APR_12)
    for amount in AMOUNTS:
        exact = amount * rate.usd_per_unit
        assert abs(usd_total(lodging(amount, "CAD"), rate) - exact) <= Decimal("0.005")


def test_the_rule_in_effect_is_the_latest_revision_already_started(policy) -> None:
    for offset in SEEDED.sample(range(365), 50):
        day = date.fromordinal(date(2027, 1, 1).toordinal() + offset)
        started = [p.effective for p in policy.revisions if p.effective <= day]
        assert policy.in_effect_on(day).effective == max(started)


def test_a_wrong_day_rate_is_never_used(published_rates) -> None:
    rate = published_rates.rate_for("CAD", APR_12)
    stale = Rate("CAD", date(2027, 4, 11), rate.usd_per_unit)
    for amount in AMOUNTS[:20]:
        with pytest.raises(ValueError, match="needs the CAD rate for 2027-04-12"):
            usd_total(lodging(amount, "CAD"), stale)
