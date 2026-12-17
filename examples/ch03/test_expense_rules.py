"""Boundary tests for the v0.2 rules. Each expected value comes from the policy text."""

from datetime import date
from decimal import Decimal

from expense_rules import (
    alcohol_reimbursable,
    meal_within_limit,
    requires_approval,
    requires_receipt,
    submitted_in_time,
    weekly_summary,
)
from sample_week import JUN_WEEK


def test_approval_follows_the_written_word_over() -> None:
    assert requires_approval(Decimal("500.01")) is True
    assert requires_approval(Decimal("499.99")) is False


def test_receipt_required_only_over_75() -> None:
    assert requires_receipt(Decimal("75.01")) is True
    assert requires_receipt(Decimal("75.00")) is False


def test_meal_limit_includes_exactly_60() -> None:
    assert meal_within_limit(Decimal("60.00")) is True
    assert meal_within_limit(Decimal("60.01")) is False


def test_alcohol_needs_both_conditions() -> None:
    assert alcohol_reimbursable(True, True) is True
    assert alcohol_reimbursable(True, False) is False
    assert alcohol_reimbursable(False, True) is False


def test_submission_window_counts_days_between_dates() -> None:
    assert submitted_in_time(date(2027, 1, 1), date(2027, 3, 1)) is True  # 59 days
    assert submitted_in_time(date(2027, 1, 1), date(2027, 3, 3)) is False  # 61 days


def test_weekly_summary_checks_each_line_not_the_total() -> None:
    summary = weekly_summary(JUN_WEEK)
    assert summary["total"] == Decimal("1334.40")
    assert summary["needs_approval"] == ["X-0104"]
    assert summary["needs_receipt"] == ["X-0101", "X-0103", "X-0104"]
