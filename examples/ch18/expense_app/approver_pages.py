"""Presentation (v1.7): the approver's pages (fictional case). The requests waiting
for the signed-in person, and one request with its line, to approve or reject.

The email's link opens a request; deciding needs a signed-in session (Aisha Rahman,
June 18). Who may open or decide what is approvals.py's decision, not this page's. A
request that doesn't exist and one the person may not open get the same answer.
"""

import sqlite3
from collections.abc import Mapping
from datetime import datetime
from html import escape

from .access import Forbidden, may_decide
from .approvals import decide_request, read_line
from .domain import Employee
from .storage import get_employee, get_request, waiting_for
from .web_pages import page


def queue_page(con: sqlite3.Connection, user: Employee) -> str:
    waiting = waiting_for(con, user.employee_id)
    if not waiting:
        return page("Requests", "<p>No requests are waiting for you.</p>\n")
    items = "".join(
        f'<li><a href="/requests/{escape(r)}">{escape(r)}</a></li>\n' for r in waiting
    )
    return page("Requests", f"<ul>\n{items}</ul>\n")


def request_page(
    method: str,
    form: Mapping[str, str],
    con: sqlite3.Connection,
    user: Employee,
    request_id: str,
    at: datetime,
) -> tuple[int, str]:
    refusal = f"{request_id} is not a request you can open."
    request = get_request(con, request_id)
    try:
        if request is None:
            raise Forbidden(refusal)
        expense, request = read_line(con, user, request.expense_id)
    except Forbidden:
        return 404, page("Not found", f"<p>{escape(refusal)}</p>\n")
    if method == "POST":
        decision = form.get("decision")
        if decision not in ("approve", "reject"):
            return 400, page("Not decided", "<p>Choose Approve or Reject.</p>\n")
        note = form.get("note", "")[:200]  # the page's limit, kept here too
        try:
            request = decide_request(
                con, user, request_id, decision == "approve", at, note
            )
        except Forbidden as error:  # may read it (an auditor), may not decide it
            return 403, page("Not yours to decide", f"<p>{escape(str(error))}.</p>\n")
        except ValueError:  # decided by someone else meanwhile (record_decision)
            return 409, page(
                "Already decided", f"<p>{escape(request_id)} was decided.</p>\n"
            )
    owner = get_employee(con, expense.employee_id)
    rows = {
        "Line": expense.expense_id,
        "Employee": owner.name,
        "Date": expense.expense_date.isoformat(),
        "Category": expense.category,
        "Total paid": f"{expense.total_paid} {expense.currency}",
        "Policy revision": request.policy_version,
        "Status": request.status,
    }
    body = "<dl>\n" + "".join(
        f"<dt>{name}</dt><dd>{escape(value)}</dd>\n" for name, value in rows.items()
    )
    body += "</dl>\n"
    if request.status == "pending" and may_decide(user, request):
        body += (
            f'<form method="post" action="/requests/{escape(request_id)}">\n'
            '<label for="note">Note (optional)</label>\n'
            '<input id="note" name="note" maxlength="200">\n'
            '<button name="decision" value="approve">Approve</button>\n'
            '<button name="decision" value="reject">Reject</button>\n</form>\n'
        )
    return 200, page(f"Request {request_id}", body)
