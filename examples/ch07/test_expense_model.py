"""Tests for the v0.4 model: behavior, state changes, validation, one owner per rule."""

from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from expense_model import Employee, Expense, ExpensePolicy, open_request
from single_source_check import duplicated_limits

POLICY = ExpensePolicy(version="test")
JUN = Employee("E-114", "Jun Park", "employee", manager_id="E-103", region="West")
WHEN = datetime(2027, 3, 30, 9, 15)


def line(amount: str, **extra) -> Expense:
    return Expense(
        "X-9", "E-114", date(2027, 3, 29), "lodging", Decimal(amount), **extra
    )


def test_total_paid_includes_tax_and_tip() -> None:
    dinner = line("430.00", tax=Decimal("30.00"), tip=Decimal("40.00"))
    assert dinner.total_paid == Decimal("500.00")


def test_policy_owns_the_boundaries() -> None:
    assert POLICY.requires_approval(line("500.00")) is True
    assert POLICY.requires_receipt(line("75.00")) is False


def test_changing_the_policy_changes_every_decision_that_uses_it() -> None:
    directors = ExpensePolicy(version="test-750", approval_limit=Decimal("750.00"))
    assert directors.requires_approval(line("600.00")) is False


def test_request_opened_only_when_required_and_sent_to_the_manager() -> None:
    assert open_request(line("499.99"), JUN, POLICY, "R-1") is None
    request = open_request(line("500.00"), JUN, POLICY, "R-2")
    assert request.approver_id == "E-103"
    assert (request.policy_version, request.status) == ("test", "pending")


def test_a_decision_is_final_and_only_the_approver_can_make_it() -> None:
    request = open_request(line("800.00"), JUN, POLICY, "R-3")
    with pytest.raises(PermissionError):
        request.approve(by="E-114", at=WHEN)
    request.approve(by="E-103", at=WHEN)
    with pytest.raises(ValueError):
        request.reject(by="E-103", at=WHEN, note="too late")


def test_invalid_lines_are_refused() -> None:
    with pytest.raises(ValueError):
        line("-5.00")
    with pytest.raises(ValueError):
        Expense("X-9", "E-114", date(2027, 3, 29), "golf", Decimal("10.00"))


def test_no_limit_is_written_outside_expense_policy() -> None:
    assert duplicated_limits(Path(__file__).with_name("expense_model.py")) == []
