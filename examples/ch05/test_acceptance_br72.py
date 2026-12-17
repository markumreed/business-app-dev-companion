"""Acceptance criteria for business rule BR-7.2, agreed with Renée Okafor
(fictional) on Mar 17.

Each test is one criterion, worded as the policy owner approved it. Expected values come
from the criteria, never from running the code.
"""

from decimal import Decimal

from expense_rules import line_total, requires_approval


def test_ac1_a_line_of_exactly_500_requires_approval() -> None:
    assert requires_approval(Decimal("500.00")) is True


def test_ac2_a_line_one_cent_under_does_not() -> None:
    assert requires_approval(Decimal("499.99")) is False


def test_ac3_tax_and_tip_count_toward_the_limit() -> None:
    dinner = line_total(Decimal("440.00"), tax=Decimal("35.20"), tip=Decimal("30.00"))
    assert dinner == Decimal("505.20")
    assert requires_approval(dinner) is True


def test_ac4_each_line_is_judged_alone() -> None:
    week = [Decimal("210.00"), Decimal("185.00"), Decimal("160.00")]  # total 555.00
    assert [requires_approval(amount) for amount in week] == [False, False, False]
