"""Presentation: the nightly import of corporate card transactions
(fictional card provider).

v1.2.1 (May 11): reads the provider's feed v2, which gives the amount charged and the
gratuity. Batch processing: every line is decided first, then each currency's rate is
fetched once per day, so a night's feed makes one bank call per currency and date
instead of one per line. A transaction the bank cannot price tonight is held for
tomorrow's run. It is never guessed.
"""

import logging
import sqlite3
from dataclasses import replace
from datetime import date
from decimal import InvalidOperation
from pathlib import Path

from .csv_io import money, read_rows
from .domain import ApprovalRequest, Expense
from .domain import usd_total as convert
from .policy import PolicySchedule
from .rates import RateSource, RateUnavailable
from .storage import (
    add_conversion,
    add_expense,
    add_request,
    get_employee,
    next_expense_id,
    next_request_id,
)

log = logging.getLogger(__name__)


def run_import(
    feed: Path, con: sqlite3.Connection, policies: PolicySchedule, rates: RateSource
) -> tuple[list[str], list[dict[str, str]]]:
    """Import every feed transaction; return the report and the rows held for retry."""
    report, held, decided = [], [], []

    # Pass 1: decide every line under the revision in effect on its
    # date (no bank calls).
    for row in read_rows(feed):
        ref = row["card_ref"]
        try:
            employee = get_employee(con, row["employee_id"])
            if employee is None:
                raise ValueError(f"unknown employee {row['employee_id']!r}")
            expense = Expense(
                "pending",
                employee.employee_id,
                date.fromisoformat(row["date"]),
                row["category"],
                money(row["charged"], "charged"),
                tip=money(row["gratuity"], "gratuity"),
                currency=row["currency"],
                description=row["description"],
            )
            policy = policies.in_effect_on(expense.expense_date)
            limit = policy.approval_limit_for(employee)
            log.debug(
                "%s total %s %s, limit %s",
                ref,
                expense.total_paid,
                expense.currency,
                limit,
            )
            needs = policy.requires_approval(expense, employee, expense.total_paid)
            approver = policy.approver_for(employee) if needs else None
        except (LookupError, ValueError, InvalidOperation) as error:
            report.append(f"{ref}  REJECTED: {error}")
            continue
        decided.append((row, expense, policy, approver))

    # Pass 2: one rate per currency and day; convert, then store each
    # line with its decision.
    fetched = {}
    for row, expense, policy, approver in decided:
        ref, key = row["card_ref"], (expense.currency, expense.expense_date)
        try:
            if expense.currency != "USD" and key not in fetched:
                fetched[key] = rates.rate_for(*key)
        except RateUnavailable as error:
            held.append(row)
            report.append(f"{ref}  HELD for tomorrow's run: {error}")
            continue
        rate = fetched.get(key)
        with con:
            expense = replace(expense, expense_id=next_expense_id(con))
            total = convert(expense, rate)
            add_expense(con, expense)
            if rate:
                add_conversion(con, expense, rate, total)
            if approver:
                request_id = next_request_id(con)
                add_request(
                    con,
                    ApprovalRequest(
                        request_id, expense.expense_id, approver, policy.version
                    ),
                )
        approval = "REQUIRED" if approver else "not required"
        report.append(
            f"{ref}  saved {expense.expense_id}: {expense.total_paid} "
            f"{expense.currency} = {total} USD, approval {approval}"
        )
    return report, held
