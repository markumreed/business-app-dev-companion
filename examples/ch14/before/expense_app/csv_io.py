"""Data access: read and check expense records in CSV (Kestrel Ridge, fictional)."""

import csv
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .domain import CATEGORIES, ROLES, Employee, Expense

CURRENCIES = {"USD", "CAD", "EUR"}
CENT = Decimal("0.01")


def read_rows(path: Path) -> list[dict[str, str]]:
    # newline="": let csv handle line breaks
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# 42, 42.5, or 42.50. A minus sign is read, so the rules can refuse a
# negative amount in words.
PLAIN_AMOUNT = re.compile(r"-?\d+(\.\d{1,2})?")


def money(text: str, name: str = "amount") -> Decimal:
    """An amount as typed. v1.2: plain numbers only, so "1E+3" or "NaN" is refused."""
    cleaned = text.strip()  # spaces are a formatting correction (Chapter 8, April 8)
    if PLAIN_AMOUNT.fullmatch(cleaned):
        return Decimal(cleaned)
    if re.fullmatch(r"-?\d+\.\d{3,}", cleaned):
        raise ValueError(f"{name} has more than two decimal places: {text!r}")
    raise ValueError(f"{name} must be a number like 42.50, not {text!r}")


def problems_in(row: dict[str, str], known_employees: set[str]) -> list[str]:
    """Everything wrong with one row. An empty list means the row can be loaded."""
    found = []
    if not row["employee_id"]:
        found.append("missing employee_id")
    elif row["employee_id"] not in known_employees:
        found.append(f"unknown employee {row['employee_id']!r}")
    try:
        date.fromisoformat(row["expense_date"])
    except ValueError:
        found.append(f"date is not YYYY-MM-DD: {row['expense_date']!r}")
    if row["category"] not in CATEGORIES:
        found.append(f"unknown category {row['category']!r}")
    for name in ("amount", "tax", "tip"):
        try:
            if money(row[name], name) < 0:
                found.append(f"negative {name}: {row[name]}")
        except (InvalidOperation, ValueError):
            found.append(f"{name} is not a plain number with cents: {row[name]!r}")
    if row["currency"] not in CURRENCIES:
        found.append(f"unknown currency {row['currency']!r}")
    if row["receipt_attached"] not in ("true", "false"):
        found.append(
            f"receipt_attached must be true or false: {row['receipt_attached']!r}"
        )
    return found


def duplicates(rows: list[dict[str, str]]) -> list[str]:
    """One identifier used twice, or one expense entered twice under two identifiers."""
    found, ids, facts = [], {}, {}
    for row in rows:
        key = row["expense_id"]
        if key in ids:
            found.append(f"{key}: expense_id used twice")
        ids[key] = row
        same = (
            row["employee_id"],
            row["expense_date"],
            row["category"],
            row["amount"],
            row["tax"],
        )
        if same in facts and facts[same] != key:
            found.append(
                f"{facts[same]} and {key}: same employee, date, category, and amounts"
            )
        facts[same] = key
    return found


def parse_employee(row: dict[str, str]) -> Employee:
    if row["role"] not in ROLES:
        raise ValueError(f"unknown role {row['role']!r}")
    return Employee(
        row["employee_id"],
        row["name"],
        row["role"],
        row["manager_id"] or None,
        row["region"],
    )


def parse_expense(row: dict[str, str]) -> Expense:
    return Expense(
        expense_id=row["expense_id"],
        employee_id=row["employee_id"],
        expense_date=date.fromisoformat(row["expense_date"]),
        category=row["category"],
        amount=money(row["amount"]),
        tax=money(row["tax"]),
        tip=money(row["tip"]),
        currency=row["currency"],
        description=row["description"],
        receipt_attached=row["receipt_attached"] == "true",
        attendees=int(row["attendees"]),
        submitted_date=date.fromisoformat(row["submitted_date"])
        if row["submitted_date"]
        else None,
    )
