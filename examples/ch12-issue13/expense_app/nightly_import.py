"""Presentation: the nightly import of corporate card transactions
(fictional card provider).

A transaction the bank cannot price tonight is held for tomorrow's run.
It is never guessed.
"""

import sqlite3
from datetime import date
from decimal import InvalidOperation
from pathlib import Path

from .csv_io import money, read_rows
from .policy import PolicySchedule
from .rates import RateSource, RateUnavailable
from .services import Rejected, submit_expense


def run_import(
    feed: Path, con: sqlite3.Connection, policies: PolicySchedule, rates: RateSource
) -> tuple[list[str], list[dict[str, str]]]:
    """Import every feed transaction; return the report and the rows held for retry."""
    report, held = [], []
    for row in read_rows(feed):
        ref = row["card_ref"]
        try:
            result = submit_expense(
                con,
                policies,
                rates,
                row["employee_id"],
                date.fromisoformat(row["date"]),
                row["category"],
                money(row["amount"]),
                money(row["tax"]),
                money(row["tip"]),
                row["currency"],
                row["description"],
            )
        except RateUnavailable as error:
            held.append(row)
            report.append(f"{ref}  HELD for tomorrow's run: {error}")
        except (Rejected, ValueError, InvalidOperation) as error:
            report.append(f"{ref}  REJECTED: {error}")
        else:
            x = result.expense
            approval = "REQUIRED" if result.request else "not required"
            report.append(
                f"{ref}  saved {x.expense_id}: {x.total_paid} {x.currency} = "
                f"{result.total_usd} USD, approval {approval}"
            )
    return report, held
