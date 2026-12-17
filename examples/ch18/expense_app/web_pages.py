"""Presentation (v1.4): the expense pages an employee uses on a phone,
"check, then submit." v1.6: the employee is the signed-in person, never a typed ID.

One form, two steps. "Check this line" shows what EP-7 will do with the line, and why,
without saving or sending anything (preview_expense). "Submit" then makes the same
decision and stores it (submit_expense). Values typed in are never lost: an error
redisplays the form with everything entered and a message next to the field. This module
holds wording, not rules.
"""

import sqlite3
from collections.abc import Mapping
from datetime import date
from decimal import InvalidOperation
from html import escape

from .csv_io import money
from .domain import Employee, company_today
from .policy import PolicySchedule
from .preview import Preview, preview_expense
from .rates import RateSource, RateUnavailable
from .services import Rejected, Submission, submit_expense

# Everyday words for the domain's category codes (usability round 1, finding I1).
CATEGORY_LABELS = {
    "meals": "Meal (just you or colleagues)",
    "client_entertainment": "Meal or event with a client",
    "lodging": "Hotel or other lodging",
    "airfare": "Flight",
    "ground_transport": "Taxi, train, or parking",
    "supplies": "Supplies or equipment",
}
CURRENCIES = ("USD", "EUR", "CAD")
LABELS = {
    "date": "Date of the expense",
    "category": "What was it?",
    "total": "Total paid, including tax and tip",
    "tip": "Of which tip (if any)",
    "tax": "Of which tax (if any)",
    "currency": "Currency",
    "description": "What it was for (no card or account numbers)",  # v1.6
}
# Messages from the service layer, and the field each one is about.
FIELD_OF = {
    "submitted before": "date",
    "no revision": "date",
    "unknown category": "category",
    "not an ISO 4217": "currency",
}

STYLE = """
body {
  font: 1rem/1.5 system-ui, sans-serif;
  margin: 0 auto; max-width: 32rem; padding: 1rem;
}
label { display: block; font-weight: 600; margin-top: 1rem; }
input, select, button {
  font: inherit; min-height: 44px; width: 100%; box-sizing: border-box;
}
input[type="checkbox"] {
  width: 24px; height: 24px; min-height: 24px; margin: 0 0.5rem 0 0;
}
.check { display: flex; align-items: center; margin-top: 1rem; }
.check label { margin: 0; }
.error { color: #a40000; font-weight: 600; }
button { margin-top: 1rem; }
h1 { font-size: 1.5rem; line-height: 1.25; }
dt { font-weight: 600; margin-top: 0.75rem; }
dd { margin: 0 0 0 1rem; }
"""


class FieldError(ValueError):
    def __init__(self, field: str, message: str) -> None:
        super().__init__(message)
        self.field = field


def page(title: str, body: str) -> str:
    return (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{escape(title)} · Kestrel Ridge expenses</title>\n"
        f"<style>{STYLE}</style>\n</head>\n"
        f"<body>\n<main>\n<h1>{escape(title)}</h1>\n{body}</main>\n</body>\n</html>\n"
    )


def field(
    name: str, values: Mapping[str, str], error: FieldError | None, **attrs: str
) -> str:
    """A labeled input; an error about this field appears right above it."""
    note, extra = "", "".join(f' {key}="{escape(val)}"' for key, val in attrs.items())
    if error and error.field == name:
        note = f'<p id="{name}-error" class="error">{escape(str(error))}</p>\n'
        extra += f' aria-invalid="true" aria-describedby="{name}-error"'
    value = escape(values.get(name, ""))
    return (
        f'<label for="{name}">{LABELS[name]}</label>\n{note}'
        f'<input id="{name}" name="{name}" value="{value}"{extra}>\n'
    )


def choice(
    name: str, options: Mapping[str, str], values: Mapping[str, str], error=None
) -> str:
    note, extra = "", ""
    if error and error.field == name:
        note = f'<p id="{name}-error" class="error">{escape(str(error))}</p>\n'
        extra = f' aria-invalid="true" aria-describedby="{name}-error"'
    items = "".join(
        f'<option value="{code}"{" selected" if values.get(name) == code else ""}>'
        f"{escape(text)}</option>"
        for code, text in options.items()
    )
    return (
        f'<label for="{name}">{LABELS[name]}</label>\n{note}'
        f'<select id="{name}" name="{name}"{extra}>{items}</select>\n'
    )


def entry_page(
    user: Employee, values: Mapping[str, str], error: FieldError | None = None
) -> str:
    """The form, filled with whatever was entered before."""
    top = (
        f'<p class="error" role="alert">Not saved yet: {escape(str(error))}</p>\n'
        if error
        else ""
    )
    receipt = " checked" if values.get("receipt") == "on" else ""
    body = (
        f"{top}<p>Signed in as {escape(user.name)} ({escape(user.employee_id)}).</p>\n"
        "<p>Check a line before you submit it. Nothing is sent until you "
        "choose Submit.</p>\n"
        '<form method="post" action="/expenses">\n'
        + field("date", values, error, type="date")
        + choice("category", {"": "Choose one", **CATEGORY_LABELS}, values, error)
        + field("total", values, error, inputmode="decimal")
        + field("tip", values, error, inputmode="decimal")
        + field("tax", values, error, inputmode="decimal")
        + choice("currency", {c: c for c in CURRENCIES}, values, error)
        + field("description", values, error)
        + '<div class="check"><input type="checkbox" id="receipt" '
        f'name="receipt"{receipt}>'
        '<label for="receipt">I have the receipt</label></div>\n'
        '<button name="action" value="check">Check this line</button>\n</form>\n'
    )
    return page("Record an expense", body)


def preview_page(values: Mapping[str, str], preview: Preview) -> str:
    """What will happen if the employee submits, and why; nothing has been sent."""
    who = preview.approver.name if preview.approver else None
    approval = f"Needed from {escape(who)}" if who else "Not needed"
    receipt = "Required" if preview.receipt_required else "Not required"
    kept = "".join(
        f'<input type="hidden" name="{name}" value="{escape(values.get(name, ""))}">\n'
        for name in (*LABELS, "receipt")
    )
    send = f"Submit and send to {escape(who)} for approval" if who else "Submit"
    reasons = "".join(f"<li>{escape(reason)}</li>" for reason in preview.reasons)
    others = "".join(f"<li>{escape(note)}</li>" for note in preview.not_checked)
    body = (
        "<p><strong>Not sent yet.</strong> This is what will happen "
        "if you submit.</p>\n"
        f"<dl>\n<dt>Total</dt><dd>{preview.total_usd} USD</dd>\n"
        f"<dt>Manager's approval</dt><dd>{approval}</dd>\n"
        f"<dt>Receipt</dt><dd>{receipt}</dd>\n</dl>\n"
        f"<p>Why:</p>\n<ul>{reasons}</ul>\n<p>Not checked "
        f"here:</p>\n<ul>{others}</ul>\n"
        f'<form method="post" action="/expenses">\n{kept}'
        f'<button name="action" value="submit">{send}</button>\n'
        '<button name="action" value="change">Change something</button>\n</form>\n'
    )
    return page("Check before you submit", body)


def saved_page(submission: Submission) -> str:
    who = submission.approver.name if submission.approver else None
    sent = f"Sent to {escape(who)} for approval." if who else "No approval needed."
    body = (
        f"<p>Saved {submission.expense.expense_id}: {submission.total_usd} USD. "
        f"{sent}</p>\n"
    )
    return page("Saved", body)


def read_line(form: Mapping[str, str], user: Employee, today: date) -> dict:
    """The form's text as service-layer arguments; a FieldError names the field."""
    for name in ("date", "category", "total"):
        if not form.get(name, "").strip():
            raise FieldError(name, f"{LABELS[name]} is missing.")
    amounts = {}
    for name in ("total", "tip", "tax"):
        try:
            amounts[name] = money(form.get(name) or "0.00", LABELS[name])
        except (ValueError, InvalidOperation) as error:
            raise FieldError(name, f"{error}.") from None
    total, tip, tax = amounts["total"], amounts["tip"], amounts["tax"]
    if tip + tax > total:
        raise FieldError("total", "The total must include the tip and tax.")
    try:
        day = date.fromisoformat(form["date"])
    except ValueError:
        raise FieldError("date", "Date of the expense is not a date.") from None
    return {
        "employee_id": user.employee_id,  # never from the form
        "expense_date": day,
        "category": form["category"],
        "amount": total - tip - tax,  # the domain's amount is before tax and tip
        "tax": tax,
        "tip": tip,
        "currency": form.get("currency") or "USD",
        "description": form.get("description", ""),
        "receipt_attached": form.get("receipt") == "on",
        "submitted": today,
    }


def handle(
    form: Mapping[str, str],
    con: sqlite3.Connection,
    policies: PolicySchedule,
    rates: RateSource,
    user: Employee,
    today: date | None = None,
) -> tuple[int, str]:
    """A signed-in employee's request to /expenses: show the form, check a line,
    change it, or submit it."""
    action = form.get("action", "")
    if action in ("", "change"):
        return 200, entry_page(user, form)
    try:
        line = read_line(form, user, today or company_today())  # v1.7.1
        if action == "check":
            return 200, preview_page(
                form, preview_expense(con, policies, rates, **line)
            )
        submission = submit_expense(con, policies, rates, **line)
    except FieldError as error:
        return 400, entry_page(user, form, error)
    except Rejected as error:
        name = next(
            (f for text, f in FIELD_OF.items() if str(error).startswith(text)), ""
        )
        return 400, entry_page(user, form, FieldError(name, str(error)))
    except RateUnavailable as error:
        return 503, entry_page(
            user, form, FieldError("", f"{error}. Please try again in a few minutes.")
        )
    return 201, saved_page(submission)
