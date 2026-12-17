"""Who may do what (v1.6): the authorization table as tests (fictional case).

Oracle: the access rules agreed on June 16 (Chapter 17). Everyone reads their own lines;
a manager or regional director also reads direct reports' lines and decides the requests
assigned to them; Accounts Payable and audit read every line and decide none. Two lines
need approval: Mei Chen's (approver Aisha Rahman) and Aisha's own (approver Lucia
Ferreira).
"""

from datetime import date, datetime
from decimal import Decimal

import pytest
from expense_app import access
from expense_app.access import Forbidden
from expense_app.approvals import decide_request, read_line
from expense_app.services import submit_expense
from expense_app.storage import get_employee

NOON = datetime(2027, 6, 16, 12, 0)
PEOPLE = {"Mei": "E-117", "Jun": "E-114", "Aisha": "E-103", "Rafael": "E-104",
          "Lucia": "E-102", "Marcus": "E-106", "Elena": "E-107"}  # fmt: skip
# person: (read Mei's line, decide Mei's request, read Aisha's line, decide Aisha's)
EXPECTED = {
    "Mei": (True, False, False, False),
    "Jun": (False, False, False, False),
    "Aisha": (True, True, True, False),  # never her own request
    "Rafael": (False, False, False, False),  # another region's manager
    "Lucia": (False, False, True, True),  # direct reports only: Aisha, not Mei
    "Marcus": (True, False, True, False),
    "Elena": (True, False, True, False),
}


@pytest.fixture
def two_lines(con, policy, published_rates):
    """Mei's and Aisha's hotels, $600.00 each, both waiting for approval."""
    found = []
    for who in ("E-117", "E-103"):
        s = submit_expense(
            con, policy, published_rates, who, date(2027, 6, 14), "lodging",
            Decimal("600.00"), submitted=date(2027, 6, 15),
        )  # fmt: skip
        found.append((s.expense.expense_id, s.request.request_id))
    return found


def allowed(action, *args) -> bool:
    try:
        action(*args)
    except Forbidden:
        return False
    return True


@pytest.mark.parametrize("person", EXPECTED)
def test_each_person_can_do_exactly_what_the_table_says(con, two_lines, person):
    user = get_employee(con, PEOPLE[person])
    (mei_line, mei_request), (aisha_line, aisha_request) = two_lines
    actual = (
        allowed(read_line, con, user, mei_line),
        allowed(decide_request, con, user, mei_request, True, NOON),
        allowed(read_line, con, user, aisha_line),
        allowed(decide_request, con, user, aisha_request, True, NOON),
    )
    assert actual == EXPECTED[person]


def test_a_refused_decision_changes_nothing(con, two_lines):
    _, mei_request = two_lines[0]
    before = con.execute("SELECT * FROM approval_requests").fetchall()
    audit = con.execute("SELECT COUNT(*) FROM audit_log").fetchone()
    with pytest.raises(Forbidden):
        decide_request(con, get_employee(con, "E-107"), mei_request, True, NOON)
    assert con.execute("SELECT * FROM approval_requests").fetchall() == before
    assert con.execute("SELECT COUNT(*) FROM audit_log").fetchone() == audit


def test_a_missing_line_and_a_forbidden_line_look_the_same(con, two_lines):
    jun = get_employee(con, "E-114")
    messages = []
    for line in (two_lines[0][0], "X-9999"):
        with pytest.raises(Forbidden) as refused:
            read_line(con, jun, line)
        messages.append(str(refused.value).replace(line, "?"))
    assert messages[0] == messages[1]


def test_a_role_missing_from_the_table_gets_nothing(con, two_lines, monkeypatch):
    """Deny by default: take audit out of the table and Elena can read nothing."""
    monkeypatch.delitem(access.GRANTS, "auditor")
    elena = get_employee(con, "E-107")
    assert not allowed(read_line, con, elena, two_lines[0][0])
