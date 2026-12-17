"""Save and load expense lines as JSON without losing a cent (v0.5, first step)."""

import json
import os
from dataclasses import asdict
from datetime import date
from decimal import Decimal
from pathlib import Path

from expense_model import Expense

MONEY = ("amount", "tax", "tip")
DATES = ("expense_date", "submitted_date")


def to_record(expense: Expense) -> dict:
    record = asdict(expense)
    for name in MONEY:
        record[name] = str(record[name])  # "462.13": exact text, never a binary float
    for name in DATES:
        record[name] = record[name].isoformat() if record[name] else None
    return record


def from_record(record: dict) -> Expense:
    for name in MONEY:
        record[name] = Decimal(record[name])
    for name in DATES:
        record[name] = date.fromisoformat(record[name]) if record[name] else None
    return Expense(**record)


def save(path: Path, expenses: list[Expense]) -> None:
    """Write a new file, then swap it in, so a failure never leaves half a file."""
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as f:
        json.dump([to_record(e) for e in expenses], f, indent=2)
    os.replace(temporary, path)


def load(path: Path) -> list[Expense]:
    with path.open(encoding="utf-8") as f:
        return [from_record(record) for record in json.load(f)]
