"""An assistant's JSON save and load (a constructed teaching example). Do not use."""

import json
from dataclasses import asdict
from datetime import date
from decimal import Decimal

from expense_model import Expense


def _encode(value):
    if isinstance(value, Decimal):
        # the fix it proposed for "Decimal is not JSON serializable"
        return float(value)
    if isinstance(value, date):
        return value.isoformat()
    raise TypeError(f"cannot store {type(value).__name__}")


def save(path, expenses: list[Expense]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump([asdict(e) for e in expenses], f, default=_encode)


def load(path) -> list[Expense]:
    with open(path, encoding="utf-8") as f:
        rows = json.load(f)
    expenses = []
    for row in rows:
        for name in ("amount", "tax", "tip"):
            row[name] = Decimal(row[name])
        for name in ("expense_date", "submitted_date"):
            row[name] = date.fromisoformat(row[name]) if row[name] else None
        expenses.append(Expense(**row))
    return expenses
