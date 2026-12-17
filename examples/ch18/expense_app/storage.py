"""Data access: store and retrieve expense records in SQLite (v1.0, fictional).

v1.7: connect() brings the tables up to date with migrations.py, and a database file
uses write-ahead logging, so people reading pages don't wait for someone saving a line.
"""

import sqlite3
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from .csv_io import parse_employee, parse_expense, read_rows
from .domain import ApprovalRequest, Employee, Expense, Rate
from .migrations import migrate

CENT = Decimal("0.01")


def connect(path: Path | str) -> sqlite3.Connection:
    con = sqlite3.connect(path)
    # SQLite does not enforce foreign keys unless asked
    con.execute("PRAGMA foreign_keys = ON")
    if str(path) != ":memory:":
        con.execute("PRAGMA journal_mode = WAL")  # kept in the file once set
    migrate(con)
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


def add_conversion(
    con: sqlite3.Connection, x: Expense, rate: Rate, total_usd: Decimal
) -> None:
    """Rule 7.7 evidence: the rate used, the date it was published for, the result."""
    con.execute(
        "INSERT INTO conversions VALUES (?, ?, ?, ?)",
        (
            x.expense_id,
            str(rate.usd_per_unit),
            rate.on.isoformat(),
            to_cents(total_usd),
        ),
    )


# Read
def get_employee(con: sqlite3.Connection, employee_id: str) -> Employee | None:
    row = con.execute(
        "SELECT * FROM employees WHERE employee_id = ?", (employee_id,)
    ).fetchone()
    return None if row is None else Employee(*row)


# v1.7: the highest number, compared as a number. As text, "X-9999" comes after
# "X-10000", so the next ID would be one that already exists.
def next_expense_id(con: sqlite3.Connection) -> str:
    latest = con.execute(
        "SELECT max(CAST(substr(expense_id, 3) AS INTEGER)) FROM expenses"
    ).fetchone()[0]
    return f"X-{latest + 1 if latest else 1001}"


def next_request_id(con: sqlite3.Connection) -> str:
    latest = con.execute(
        "SELECT max(CAST(substr(request_id, 3) AS INTEGER)) FROM approval_requests"
    ).fetchone()[0]
    return f"R-{latest + 1 if latest else 1:04d}"


def lines_for(
    con: sqlite3.Connection, employee_id: str
) -> list[tuple[Expense, str | None]]:
    """An employee's lines, oldest first, each with its approval status (or None)."""
    rows = con.execute(
        "SELECT x.expense_id, r.status FROM expenses AS x "
        "LEFT JOIN approval_requests AS r ON r.expense_id = x.expense_id "
        "WHERE x.employee_id = ? ORDER BY x.expense_date, x.expense_id",
        (employee_id,),
    ).fetchall()
    return [(get_expense(con, expense_id), status) for expense_id, status in rows]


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


def get_conversion(
    con: sqlite3.Connection, expense_id: str
) -> tuple[Decimal, str, Decimal] | None:
    """One line's stored rate, its date, and U.S.-dollar total (None for USD lines)."""
    row = con.execute(
        "SELECT usd_per_unit, rate_date, usd_total_cents FROM conversions "
        "WHERE expense_id = ?",
        (expense_id,),
    ).fetchone()
    return None if row is None else (Decimal(row[0]), row[1], from_cents(row[2]))


# v1.7: a card transaction can be stored only once (the table's primary key)
def add_card_transaction(
    con: sqlite3.Connection, card_ref: str, expense_id: str
) -> None:
    con.execute("INSERT INTO card_transactions VALUES (?, ?)", (card_ref, expense_id))


def imported_as(con: sqlite3.Connection, card_ref: str) -> str | None:
    row = con.execute(
        "SELECT expense_id FROM card_transactions WHERE card_ref = ?", (card_ref,)
    ).fetchone()
    return None if row is None else row[0]


# v1.7: the requests waiting for one approver, oldest first
def waiting_for(con: sqlite3.Connection, approver_id: str) -> list[str]:
    rows = con.execute(
        "SELECT request_id FROM approval_requests "
        "WHERE approver_id = ? AND status = 'pending' ORDER BY request_id",
        (approver_id,),
    ).fetchall()
    return [request_id for (request_id,) in rows]


# v1.6: a request, by its own ID or by its line's
def get_request(con: sqlite3.Connection, request_id: str) -> ApprovalRequest | None:
    row = con.execute(
        "SELECT * FROM approval_requests WHERE request_id = ?", (request_id,)
    ).fetchone()
    return None if row is None else _request(row)


def request_for(con: sqlite3.Connection, expense_id: str) -> ApprovalRequest | None:
    row = con.execute(
        "SELECT * FROM approval_requests WHERE expense_id = ?", (expense_id,)
    ).fetchone()
    return None if row is None else _request(row)


def _request(row: tuple) -> ApprovalRequest:
    *ids, status, decided, note = row
    when = datetime.fromisoformat(decided) if decided else None
    return ApprovalRequest(*ids, status=status, decided_at=when, note=note)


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
