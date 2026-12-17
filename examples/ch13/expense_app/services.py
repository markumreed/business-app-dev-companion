"""Service layer: every interface submits expense lines through submit_expense, so every
interface applies the same rules in the same order. v1.1: the EP-7 revision in effect
on the expense date decides (CR-12)."""

import sqlite3
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .domain import ZERO, ApprovalRequest, Employee, Expense, Rate
from .domain import usd_total as convert
from .policy import PolicySchedule, open_request
from .rates import RateSource
from .storage import (
    add_conversion,
    add_expense,
    add_request,
    get_employee,
    next_expense_id,
    next_request_id,
)


class Rejected(ValueError):
    """The input cannot be an expense line. The message says why, in business terms."""


@dataclass(frozen=True)
class Submission:
    expense: Expense
    employee: Employee
    total_usd: Decimal
    rate: Rate | None
    request: ApprovalRequest | None
    receipt_required: bool


def submit_expense(
    con: sqlite3.Connection,
    policies: PolicySchedule,
    rates: RateSource,
    employee_id: str,
    expense_date: date,
    category: str,
    amount: Decimal,
    tax: Decimal = ZERO,
    tip: Decimal = ZERO,
    currency: str = "USD",
    description: str = "",
    receipt_attached: bool = False,
    attendees: int = 1,
    submitted: date | None = None,
) -> Submission:
    employee = get_employee(con, employee_id)
    if employee is None:
        raise Rejected(f"unknown employee {employee_id!r}")
    try:
        expense = Expense(
            next_expense_id(con),
            employee_id,
            expense_date,
            category,
            amount,
            tax,
            tip,
            currency,
            description,
            receipt_attached,
            attendees,
            submitted,
        )
    except ValueError as error:
        raise Rejected(str(error)) from None

    # Rule 7.7 first: convert, then apply 7.2 and 7.3 to the U.S.-dollar total.
    # may raise
    rate = None if currency == "USD" else rates.rate_for(currency, expense_date)
    total = convert(expense, rate)
    try:
        # the rules in force on the expense date
        policy = policies.in_effect_on(expense_date)
        request = open_request(expense, total, employee, policy, next_request_id(con))
    # no revision in effect; no approver on record
    except (LookupError, ValueError) as error:
        raise Rejected(str(error)) from None

    with con:  # the line, its conversion, and its approval request are stored together
        add_expense(con, expense)
        if rate:
            add_conversion(con, expense, rate, total)
        if request:
            add_request(con, request)
    return Submission(
        expense, employee, total, rate, request, policy.requires_receipt(total)
    )
