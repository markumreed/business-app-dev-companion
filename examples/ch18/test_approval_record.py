"""The approval record and the expense line refuse impossible states
(v1.2; fictional case).

Adopted from the assistant's suite (May 5) after each expected outcome was
checked against the model's rules from Chapter 7: a request is decided once, only
by its approver, and a rejection needs a reason; a line has a known category, no
negative amounts, an ISO currency code, at least one attendee, and is not
submitted before it happened.
"""

from datetime import date, datetime
from decimal import Decimal

import pytest
from expense_app.domain import ApprovalRequest, Expense

NOON = datetime(2027, 5, 6, 12, 0)
LINE = {"expense_id": "X-1", "employee_id": "E-117", "expense_date": date(2027, 4, 12),
        "category": "meals", "amount": Decimal("42.00")}  # fmt: skip


@pytest.mark.parametrize(
    "change",
    [
        {"category": "golf"},
        {"amount": Decimal("-1.00")},
        {"currency": "cad"},
        {"attendees": 0},
        {"submitted_date": date(2027, 4, 11)},
    ],
    ids=[
        "unknown category",
        "negative amount",
        "lowercase currency",
        "no attendees",
        "early",
    ],
)
def test_an_impossible_line_is_refused(change) -> None:
    with pytest.raises(ValueError):
        Expense(**{**LINE, **change})


def test_a_request_is_decided_once_by_its_approver_with_reasons_for_rejection() -> None:
    request = ApprovalRequest("R-1", "X-1", "E-103", "EP-7 rev. 2027-03-22")
    with pytest.raises(PermissionError):
        request.approve("E-117", NOON)  # the submitter is not the approver
    with pytest.raises(ValueError):
        request.reject("E-103", NOON, "")  # a rejection needs a reason
    request.approve("E-103", NOON)
    assert (request.status, request.decided_at) == ("approved", NOON)
    with pytest.raises(ValueError):
        request.reject("E-103", NOON, "changed my mind")  # decided once
