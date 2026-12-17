"""Tests an assistant wrote for policy.py and domain.py (a
constructed teaching example).

Theo Brandt's prompt, May 5: "Write pytest tests for expense_app/policy.py and
expense_app/domain.py. Aim for 100% coverage." The file is kept out of the
suite (its name doesn't start with test_); coverage_check.py and
mutation_check.py run it on purpose.
"""

from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest
from expense_app.domain import ApprovalRequest, Employee, Expense, Rate, usd_total
from expense_app.policy import open_request
from expense_app.policy_source import load_policies

POLICIES = load_policies(Path(__file__).with_name("policies"))
OLD = POLICIES.in_effect_on(date(2027, 3, 1))
NEW = POLICIES.in_effect_on(date(2027, 8, 1))
EMPLOYEE = Employee("E-1", "Test Employee", "employee", "E-2", "West")
DIRECTOR = Employee("E-3", "Test Director", "regional_director", None, "Sales")
NO_MANAGER = Employee("E-4", "No Manager", "manager", None, "HQ")
NOON = datetime(2027, 3, 2, 12, 0)


def line(amount: str, category: str = "lodging", currency: str = "USD") -> Expense:
    return Expense(
        "X-1", "E-1", date(2027, 3, 1), category, Decimal(amount), currency=currency
    )


def test_large_amount_requires_approval() -> None:
    assert OLD.requires_approval(line("1000.00"), EMPLOYEE, Decimal("1000.00"))


def test_small_amount_does_not_require_approval() -> None:
    assert not OLD.requires_approval(line("100.00"), EMPLOYEE, Decimal("100.00"))


def test_director_limit() -> None:
    assert NEW.requires_approval(line("1000.00"), DIRECTOR, Decimal("1000.00"))
    assert not NEW.requires_approval(line("100.00"), DIRECTOR, Decimal("100.00"))


def test_client_entertainment_always_requires_approval() -> None:
    assert NEW.requires_approval(
        line("10.00", "client_entertainment"), EMPLOYEE, Decimal("10.00")
    )


def test_zero_amount_client_entertainment_requires_approval() -> None:
    assert NEW.requires_approval(
        line("0.00", "client_entertainment"), EMPLOYEE, Decimal("0.00")
    )


def test_approval_limit_for() -> None:
    assert NEW.approval_limit_for(DIRECTOR) == NEW.director_approval_limit
    assert OLD.approval_limit_for(DIRECTOR) == OLD.approval_limit


def test_approver_for() -> None:
    assert OLD.approver_for(EMPLOYEE) == "E-2"
    assert NEW.approver_for(DIRECTOR) == NEW.director_approver
    with pytest.raises(ValueError):
        OLD.approver_for(NO_MANAGER)


def test_requires_receipt() -> None:
    assert OLD.requires_receipt(Decimal("200.00"))
    assert not OLD.requires_receipt(Decimal("10.00"))


def test_submitted_in_time() -> None:
    assert OLD.submitted_in_time(line("10.00"), date(2027, 3, 11))
    assert not OLD.submitted_in_time(line("10.00"), date(2027, 6, 1))


def test_in_effect_on() -> None:
    assert OLD.version == "EP-7 rev. 2027-03-22"
    assert NEW.version == "EP-7 rev. 2027-04-30"
    with pytest.raises(LookupError):
        POLICIES.in_effect_on(date(2026, 6, 1))


def test_open_request() -> None:
    assert open_request(line("100.00"), Decimal("100.00"), EMPLOYEE, OLD, "R-1") is None
    request = open_request(line("1000.00"), Decimal("1000.00"), EMPLOYEE, OLD, "R-1")
    assert request.approver_id == "E-2" and request.status == "pending"


def test_usd_total() -> None:
    assert usd_total(line("100.00"), None) == Decimal("100.00")
    cad = line("100.00", currency="CAD")
    rate = Rate("CAD", cad.expense_date, Decimal("0.7146"))
    expected = (cad.total_paid * rate.usd_per_unit).quantize(
        Decimal("0.01"), ROUND_HALF_UP
    )
    assert usd_total(cad, rate) == expected
    with pytest.raises(ValueError):
        usd_total(cad, None)


def test_total_paid() -> None:
    assert line("100.00").total_paid == Decimal("100.00")


@pytest.mark.parametrize(
    "changes",
    [
        {"category": "golf"},
        {"amount": Decimal("-1.00")},
        {"currency": "cad"},
        {"attendees": 0},
        {"submitted_date": date(2027, 2, 1)},
    ],
)
def test_invalid_expense(changes) -> None:
    fields = {
        "expense_id": "X-1",
        "employee_id": "E-1",
        "expense_date": date(2027, 3, 1),
        "category": "meals",
        "amount": Decimal("10.00"),
    }
    with pytest.raises(ValueError):
        Expense(**{**fields, **changes})


def test_unknown_role() -> None:
    with pytest.raises(ValueError):
        Employee("E-9", "X", "intern", None, "HQ")


def test_approval_request_lifecycle() -> None:
    request = ApprovalRequest("R-1", "X-1", "E-2", "EP-7")
    request.approve("E-2", NOON)
    assert request.status == "approved"
    with pytest.raises(ValueError):
        request.reject("E-2", NOON, "too late")
    other = ApprovalRequest("R-2", "X-2", "E-2", "EP-7")
    with pytest.raises(ValueError):
        other.reject("E-2", NOON, "")
    with pytest.raises(PermissionError):
        other.approve("E-9", NOON)
    other.reject("E-2", NOON, "no receipt")
    assert other.status == "rejected"
