"""Aisha Rahman's approval queue on Monday, June 7 (fictional case): three lines
from her team, decided by v1.5, with the decision record each explanation may use."""

import json
import sqlite3
from datetime import date
from decimal import Decimal
from pathlib import Path

from expense_app.domain import Rate
from expense_app.explain import facts
from expense_app.policy_source import load_policies
from expense_app.policy_text import load_passages, passages_in
from expense_app.services import decide, submit_expense
from expense_app.storage import connect, get_employee, load_datasets

HERE = Path(__file__).parent
SUBMITTED = date(2027, 6, 4)
QUEUE = {
    "Mei": ("E-117", date(2027, 5, 28), "lodging", "452.00", "48.00", "0.00", "USD",
            "Hotel, Denver, trade show, two nights"),
    "Zara": ("E-123", date(2027, 5, 27), "lodging", "640.00", "83.20", "0.00", "CAD",
             "Hotel, Vancouver, store opening, two nights"),
    "Owen": ("E-120", date(2027, 6, 3), "client_entertainment", "450.00", "0.00",
             "62.40", "USD", "Dinner with a school outdoor program's buyer"),
}  # fmt: skip


class PublishedRates:
    """The fictional bank's published rates, read from its file: no network."""

    def __init__(self) -> None:
        self.table = json.loads((HERE / "bank_rates.json").read_text(encoding="utf-8"))

    def rate_for(self, currency: str, on: date) -> Rate:
        return Rate(currency, on, Decimal(self.table[currency][on.isoformat()]))


def records(
    con: sqlite3.Connection, lines: dict[str, tuple] = QUEUE
) -> dict[str, tuple[dict[str, str], str]]:
    """Each line's decision record and the policy text of the revision that decided it.

    Each line is decided, then stored, so the next line gets the next ID."""
    policies, rates = load_policies(HERE / "policies"), PublishedRates()
    passages = load_passages(HERE / "policy_text")
    found = {}
    for key, (who, day, category, amount, tax, tip, currency, note) in lines.items():
        args = (policies, rates, who, day, category, Decimal(amount), Decimal(tax),
                Decimal(tip), currency, note)  # fmt: skip
        d = decide(con, *args, submitted=SUBMITTED)
        submit_expense(con, *args, submitted=SUBMITTED)
        approver = get_employee(con, d.request.approver_id)
        rules = ("7.2", "7.7") if d.rate else ("7.2",)
        text = passages_in(passages, d.policy.version, rules)
        found[key] = (facts(d, approver), text)
    return found


def employee_names(con: sqlite3.Connection) -> frozenset[str]:
    return frozenset(row[0] for row in con.execute("SELECT name FROM employees"))


def fresh_database() -> sqlite3.Connection:
    con = connect(":memory:")
    load_datasets(con, HERE.parents[1] / "datasets")
    return con
