"""Presentation: the nightly import of corporate card transactions
(fictional card provider).

v1.3 (May 19): reads the provider's feed v2. Its "charged" column already includes the
gratuity, so the line's amount is charged minus gratuity (D-2). Every line goes through
submit_expense, which converts before it decides (D-1). One run asks the bank once per
currency and date. A transaction the bank cannot price tonight is held for tomorrow's
run. It is never guessed.

v1.7 (issue #13): each transaction is stored with its card reference, which the database
accepts only once, so running the same feed again skips what it already imported. An
operator can now re-run a night that failed.
"""

import sqlite3
from datetime import date
from decimal import InvalidOperation
from pathlib import Path

from .csv_io import money, read_rows
from .domain import Rate
from .policy import PolicySchedule
from .rates import RateSource, RateUnavailable
from .services import Rejected, submit_expense
from .storage import imported_as


class OncePerRun:
    """A rate source that asks the bank once per currency and date during one run."""

    def __init__(self, rates: RateSource) -> None:
        self.rates, self.known = rates, {}

    def rate_for(self, currency: str, on: date) -> Rate:
        if (currency, on) not in self.known:
            self.known[(currency, on)] = self.rates.rate_for(currency, on)  # may raise
        return self.known[(currency, on)]


def run_import(
    feed: Path, con: sqlite3.Connection, policies: PolicySchedule, rates: RateSource
) -> tuple[list[str], list[dict[str, str]]]:
    """Import every feed transaction; return the report and the rows held for retry."""
    report, held, once = [], [], OncePerRun(rates)
    for row in read_rows(feed):
        ref = row["card_ref"]
        if earlier := imported_as(con, ref):
            report.append(f"{ref}  already imported as {earlier}: skipped")
            continue
        try:
            charged = money(row["charged"], "charged")
            gratuity = money(row["gratuity"], "gratuity")
            result = submit_expense(
                con,
                policies,
                once,
                row["employee_id"],
                date.fromisoformat(row["date"]),
                row["category"],
                # feed v2: "charged" includes the gratuity (provider's spec)
                charged - gratuity,
                tip=gratuity,
                currency=row["currency"],
                description=row["description"],
                card_ref=ref,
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
