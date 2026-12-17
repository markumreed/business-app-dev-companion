"""Store and retrieve expense records in SQLite (v0.5, Kestrel Ridge, fictional)."""

import sqlite3
from datetime import date
from decimal import Decimal
from pathlib import Path

from csv_io import parse_employee, parse_expense, read_rows
from expense_model import ApprovalRequest, Employee, Expense

SCHEMA = Path(__file__).with_name("schema.sql")
CENT = Decimal("0.01")


def connect(path: Path | str) -> sqlite3.Connection:
    con = sqlite3.connect(path)
    # SQLite does not enforce foreign keys unless asked
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(SCHEMA.read_text(encoding="utf-8"))
    return con


def to_cents(value: Decimal) -> int:
    cents = value / CENT
    if cents != cents.to_integral_value():
        raise ValueError(f"{value} is not a whole number of cents")
    return int(cents)


def from_cents(cents: int) -> Decimal:
    return Decimal(cents) * CENT


# Create
def add_employee(con: sqlite3.Connection, e: Employee) -> None:
    con.execute(
        "INSERT INTO employees VALUES (?, ?, ?, ?, ?)",
        (e.employee_id, e.name, e.role, e.manager_id, e.region),
    )


def add_expense(con: sqlite3.Connection, x: Expense) -> None:
    con.execute(
        "INSERT INTO expenses VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            x.expense_id,
            x.employee_id,
            x.expense_date.isoformat(),
            x.category,
            to_cents(x.amount),
            to_cents(x.tax),
            to_cents(x.tip),
            x.currency,
            x.description,
            int(x.receipt_attached),
            x.attendees,
            x.submitted_date.isoformat() if x.submitted_date else None,
        ),
    )


def add_request(con: sqlite3.Connection, r: ApprovalRequest) -> None:
    con.execute(
        "INSERT INTO approval_requests (request_id, expense_id, approver_id, "
        "policy_version) VALUES (?, ?, ?, ?)",
        (r.request_id, r.expense_id, r.approver_id, r.policy_version),
    )


# Read
def get_expense(con: sqlite3.Connection, expense_id: str) -> Expense | None:
    row = con.execute(
        "SELECT * FROM expenses WHERE expense_id = ?", (expense_id,)
    ).fetchone()
    if row is None:
        return None
    (
        key,
        employee,
        spent,
        category,
        amount,
        tax,
        tip,
        currency,
        description,
        receipt,
        attendees,
        submitted,
    ) = row
    return Expense(
        key,
        employee,
        date.fromisoformat(spent),
        category,
        from_cents(amount),
        from_cents(tax),
        from_cents(tip),
        currency,
        description,
        bool(receipt),
        attendees,
        date.fromisoformat(submitted) if submitted else None,
    )


# Update: a decision and its audit entry are saved together, or not at all
def record_decision(con: sqlite3.Connection, request: ApprovalRequest) -> None:
    with con:  # commits if the block finishes; rolls back if anything in it fails
        changed = con.execute(
            "UPDATE approval_requests SET status = ?, decided_at = ?, note = ? "
            "WHERE request_id = ? AND status = 'pending'",
            (
                request.status,
                request.decided_at.isoformat(),
                request.note,
                request.request_id,
            ),
        ).rowcount
        if changed != 1:
            raise ValueError(f"{request.request_id} is not pending in the database")
        con.execute(
            "INSERT INTO audit_log (recorded_at, actor_id, action, "
            "request_id) VALUES (?, ?, ?, ?)",
            (
                request.decided_at.isoformat(),
                request.approver_id,
                request.status,
                request.request_id,
            ),
        )


# Load the synthetic datasets in one transaction
def load_datasets(con: sqlite3.Connection, folder: Path) -> None:
    with con:
        for row in read_rows(folder / "employees.csv"):
            add_employee(con, parse_employee(row))
        for row in read_rows(folder / "expenses.csv"):
            add_expense(con, parse_expense(row))
