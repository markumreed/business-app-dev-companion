"""Service layer: every interface submits expense lines through submit_expense, so every
interface applies the same rules in the same order. v1.1: the EP-7 revision in effect
on the expense date decides (CR-12). v1.4: decide applies the rules and stores
nothing; submit_expense and preview_expense (preview.py) both call it, so a preview
and a submission cannot disagree."""

import sqlite3
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal

from .domain import ZERO, ApprovalRequest, Employee, Expense, Rate
from .domain import usd_total as convert
from .policy import ExpensePolicy, PolicySchedule, open_request
from .rates import RateSource
from .storage import (
    add_card_transaction,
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
    approver: Employee | None = None  # v1.4: so a page can say who the request went to


@dataclass(frozen=True)
class Decision:
    """What the rules say about one line, before anything is stored."""

    expense: Expense
    employee: Employee
    policy: ExpensePolicy
    total_usd: Decimal
    rate: Rate | None
    request: ApprovalRequest | None


def decide(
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
) -> Decision:
    """Apply EP-7 to one line. Reads the database; writes nothing."""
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
    return Decision(expense, employee, policy, total, rate, request)


def submit_expense(
    con: sqlite3.Connection, *args, card_ref: str | None = None, **kwargs
) -> Submission:
    """Decide one line and store it, with its conversion and any approval request.
    v1.7: and with the card transaction it came from, which is stored only once.
    Its IDs are chosen again here, because other lines may have been stored while
    decide waited for the bank (issue #14)."""
    d = decide(con, *args, **kwargs)
    request = d.request
    with con:  # stored together, or not at all
        con.execute("BEGIN IMMEDIATE")  # from here, no one else can store a line
        expense = replace(d.expense, expense_id=next_expense_id(con))
        add_expense(con, expense)
        if card_ref:
            add_card_transaction(con, card_ref, expense.expense_id)
        if d.rate:
            add_conversion(con, expense, d.rate, d.total_usd)
        if request:
            request = replace(
                request,
                request_id=next_request_id(con),
                expense_id=expense.expense_id,
            )
            add_request(con, request)
    receipt = d.policy.requires_receipt(d.total_usd)
    approver = get_employee(con, request.approver_id) if request else None
    return Submission(
        expense, d.employee, d.total_usd, d.rate, request, receipt, approver
    )
