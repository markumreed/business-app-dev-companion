"""The approver's side (v1.6): read a line, and decide its request, only if allowed.

A line that doesn't exist and a line the person may not read get the same refusal, so
nobody can learn which line IDs exist by trying them. Refusals are logged by ID only.
"""

import logging
import sqlite3
from datetime import datetime

from .access import Forbidden, may_decide, may_read
from .domain import ApprovalRequest, Employee, Expense
from .storage import (
    get_employee,
    get_expense,
    get_request,
    record_decision,
    request_for,
)

log = logging.getLogger(__name__)


def read_line(
    con: sqlite3.Connection, user: Employee, expense_id: str
) -> tuple[Expense, ApprovalRequest | None]:
    expense = get_expense(con, expense_id)
    owner = get_employee(con, expense.employee_id) if expense else None
    request = request_for(con, expense_id) if expense else None
    approver = request.approver_id if request else None
    if owner is None or not may_read(user, owner, approver):
        log.warning("refused: %s read %s", user.employee_id, expense_id)
        raise Forbidden(f"{expense_id} is not a line you can open")
    return expense, request


def decide_request(
    con: sqlite3.Connection,
    user: Employee,
    request_id: str,
    approve: bool,
    at: datetime,
    note: str = "",
) -> ApprovalRequest:
    request = get_request(con, request_id)
    if request is None or not may_decide(user, request):
        log.warning("refused: %s decide %s", user.employee_id, request_id)
        raise Forbidden(f"{request_id} is not a request you can decide")
    if approve:
        request.approve(user.employee_id, at, note)
    else:
        request.reject(user.employee_id, at, note)
    record_decision(con, request)
    return request
