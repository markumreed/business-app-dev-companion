"""Checks for Appendix B's claims."""

from dataclasses import FrozenInstanceError
from datetime import datetime
from decimal import Decimal

import pytest
from approval import ApprovalRequest
from line import ExpenseLine
from plain_class import ExpenseLine as PlainLine
from rules import ApprovalRule, Claim, ReceiptRule, Rule

AT = datetime(2027, 3, 4, 9, 15)


def line(total: str) -> ExpenseLine:
    return ExpenseLine("X-1", "supplies", Decimal(total))


@pytest.mark.parametrize(
    ("total", "approval", "receipt"),
    [
        ("75.00", False, False),
        ("75.01", False, True),
        ("499.99", False, True),
        ("500.00", True, True),
    ],
)
def test_rules_at_their_boundaries(total, approval, receipt):
    assert ApprovalRule(Decimal("500.00")).applies(line(total)) is approval  # A1
    assert ReceiptRule(Decimal("75.00")).applies(line(total)) is receipt  # A4


def test_rules_apply_to_everything_paid():
    meal = ExpenseLine("X-2", "meals", Decimal("70.00"), tax=Decimal("5.01"))
    assert ReceiptRule(Decimal("75.00")).applies(meal)  # A3: 75.01 in all


def test_a_request_is_decided_once_by_its_approver():
    request = ApprovalRequest("AR-1", approver_id="E-103")
    with pytest.raises(PermissionError):
        request.approve(by="E-114", at=AT)
    request.approve(by="E-103", at=AT)
    with pytest.raises(ValueError):
        request.reject(by="E-103", at=AT)
    with pytest.raises(AttributeError):
        request.status = "pending"
    assert request.status == "approved"


def test_plain_class_compares_identity_and_dataclass_compares_values():
    assert PlainLine("X-1", "meals", Decimal("1")) != PlainLine(
        "X-1", "meals", Decimal("1")
    )
    assert line("1.00") == line("1.00")
    with pytest.raises(FrozenInstanceError):
        line("1.00").amount = Decimal("2.00")


def test_a_new_rule_needs_no_change_to_claim():
    class MealRule(Rule):
        label = "a meal"

        def applies(self, line: ExpenseLine) -> bool:
            return line.category == "meals"

    claim = Claim("E-114", [MealRule()])
    claim.add(ExpenseLine("X-0102", "meals", Decimal("48.00"), tip=Decimal("10.00")))
    assert claim.findings() == ["X-0102 58.00: a meal"]
    assert claim.total() == Decimal("58.00")
