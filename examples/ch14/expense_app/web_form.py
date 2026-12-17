"""Presentation: what the web form's handler does with the fields an employee posts.

A web framework calls handle_submission with the form's fields and sends back the
status code and message it returns. The handler holds no business rules; it
translates and reports.
"""

import sqlite3
from collections.abc import Mapping
from datetime import date
from decimal import InvalidOperation

from .csv_io import money
from .policy import PolicySchedule
from .rates import RateSource, RateUnavailable
from .services import Rejected, submit_expense

CREATED, BAD_REQUEST, SERVICE_UNAVAILABLE = 201, 400, 503


REQUIRED = ("employee", "date", "category", "amount")


def handle_submission(
    form: Mapping[str, str],
    con: sqlite3.Connection,
    policies: PolicySchedule,
    rates: RateSource,
    today: date | None = None,
) -> tuple[int, str]:
    missing = [field for field in REQUIRED if not form.get(field, "").strip()]
    if missing:  # v1.2: name the field (v1.1 said only "Not saved: 'date'")
        return BAD_REQUEST, f"Not saved: missing {', '.join(missing)}"
    try:
        result = submit_expense(
            con,
            policies,
            rates,
            form["employee"],
            date.fromisoformat(form["date"]),
            form["category"],
            money(form["amount"]),
            money(form.get("tax") or "0.00", "tax"),
            money(form.get("tip") or "0.00", "tip"),
            form.get("currency") or "USD",
            form.get("description", ""),
            form.get("receipt") == "on",
            # v1.2: a line is submitted today unless the form says otherwise, so a
            # line dated in the future is refused instead of being decided under a
            # later revision of EP-7.
            submitted=date.fromisoformat(form["submitted"])
            if form.get("submitted")
            else today or date.today(),
        )
    except (Rejected, ValueError, InvalidOperation) as error:
        return BAD_REQUEST, f"Not saved: {error}"
    except RateUnavailable as error:
        return (
            SERVICE_UNAVAILABLE,
            f"Not saved: {error}. Please try again in a few minutes.",
        )
    approval = "required" if result.request else "not required"
    return CREATED, (
        f"Saved {result.expense.expense_id}: {result.total_usd} "
        f"USD, approval {approval}"
    )
