"""Tests the assistant generated when asked to "write tests for needs_approval"
(constructed teaching example). Every expected value was read off the code itself.
"""

from prototype import needs_approval


def test_large_expense_needs_approval() -> None:
    assert needs_approval(750.0) is True


def test_small_expense_does_not_need_approval() -> None:
    assert needs_approval(120.0) is False


def test_expense_at_limit_needs_approval() -> None:
    assert needs_approval(500.0) is True
