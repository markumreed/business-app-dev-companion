"""v1.4: what will happen to a line if it is submitted, and why,
before anything is sent.

preview_expense calls decide, the same function submit_expense calls, and stores
nothing. The reasons are written for the person submitting; the list of rules it
does not check is part of every preview, so "approval not needed" is never read as
"this expense is fine".
"""

import sqlite3
from dataclasses import dataclass
from decimal import Decimal

from .domain import Employee, Rate
from .services import decide
from .storage import get_employee

# Rules the application does not apply (Chapter 13). A preview must not
# suggest that it does.
NOT_CHECKED = (
    "Meal limits and alcohol (7.4 and 7.5): Accounts Payable reviews these.",
    "The 60-day deadline for claims (7.6): not checked by this application.",
)


@dataclass(frozen=True)
class Preview:
    """The decision on a line that has not been submitted, with the reasons in words."""

    total_usd: Decimal
    rate: Rate | None
    approver: Employee | None
    receipt_required: bool
    reasons: tuple[str, ...]
    not_checked: tuple[str, ...] = NOT_CHECKED


def preview_expense(con: sqlite3.Connection, *args, **kwargs) -> Preview:
    """The decision submit_expense would make, explained. Nothing is stored or sent."""
    d = decide(con, *args, **kwargs)
    policy, total = d.policy, d.total_usd
    reasons = []
    if d.rate:
        reasons.append(
            f"Converted at the bank's rate for {d.rate.on:%B} {d.rate.on.day}: "
            f"1 {d.rate.currency} = {d.rate.usd_per_unit} USD (7.7)."
        )
    limit = policy.approval_limit_for(d.employee)
    if d.request and d.expense.category in policy.approval_at_any_amount:
        reasons.append(
            f"This category needs approval at any amount ({policy.version})."
        )
    elif d.request:
        reasons.append(
            f"{total} USD is at or over the {limit} USD limit ({policy.version}, 7.2)."
        )
    else:
        reasons.append(
            f"{total} USD is under the {limit} USD limit ({policy.version}, 7.2)."
        )
    receipt = policy.requires_receipt(total)
    if receipt:
        reasons.append(
            f"A receipt is required: {total} USD is over "
            f"{policy.receipt_limit} USD (7.3)."
        )
    else:
        reasons.append(
            f"No receipt is required: {total} USD is not over "
            f"{policy.receipt_limit} USD (7.3)."
        )
    approver = get_employee(con, d.request.approver_id) if d.request else None
    return Preview(total, d.rate, approver, receipt, tuple(reasons))
