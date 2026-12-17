"""Boundary tests for both readings of EP-7.2.

The expected values come from each written reading of the policy, not from
running the code. That is what makes these tests evidence: the oracle is the
sentence, not the program.
"""

from decimal import Decimal

import pytest
from approval_rule import (
    requires_approval_at_or_over_limit,
    requires_approval_over_limit,
)


@pytest.mark.parametrize(
    ("amount", "expected"),
    [("499.99", False), ("500.00", False), ("500.01", True)],
)
def test_reading_a_strictly_over_the_limit(amount: str, expected: bool) -> None:
    assert requires_approval_over_limit(Decimal(amount)) is expected


@pytest.mark.parametrize(
    ("amount", "expected"),
    [("499.99", False), ("500.00", True), ("500.01", True)],
)
def test_reading_b_at_or_over_the_limit(amount: str, expected: bool) -> None:
    assert requires_approval_at_or_over_limit(Decimal(amount)) is expected


@pytest.mark.parametrize("amount", ["0.01", "499.99", "500.01", "9999.99"])
def test_the_readings_agree_away_from_the_limit(amount: str) -> None:
    value = Decimal(amount)
    assert requires_approval_over_limit(value) == requires_approval_at_or_over_limit(
        value
    )
