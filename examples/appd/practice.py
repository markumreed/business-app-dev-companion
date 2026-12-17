"""A practice database: Chapter 8's tables, filled from the synthetic datasets
(Appendix D; Kestrel Ridge Outfitters, fictional).

Money is stored as whole cents, as in Chapter 8; dollars() turns cents back into a
Decimal for display.
"""

import csv
import sqlite3
from decimal import Decimal
from pathlib import Path

BOOK = Path(__file__).resolve().parents[2]
SCHEMA = BOOK / "examples" / "ch08" / "schema.sql"
DATASETS = BOOK / "datasets"


def cents(text: str) -> int:
    return int(Decimal(text) * 100)


def dollars(amount_in_cents: int) -> Decimal:
    return Decimal(amount_in_cents).scaleb(-2)


def connect() -> sqlite3.Connection:
    """An in-memory database with Chapter 8's schema and the synthetic records."""
    con = sqlite3.connect(":memory:")
    con.execute("PRAGMA foreign_keys = ON")  # off by default in SQLite
    con.executescript(SCHEMA.read_text(encoding="utf-8"))
    with open(DATASETS / "employees.csv", newline="", encoding="utf-8") as file:
        employees = list(csv.DictReader(file))
    with con:  # one transaction: every row is saved, or none is
        con.executemany(
            "INSERT INTO employees VALUES (?, ?, ?, ?, ?)",
            [
                (
                    e["employee_id"],
                    e["name"],
                    e["role"],
                    e["manager_id"] or None,
                    e["region"],
                )
                for e in employees
            ],
        )
        with open(DATASETS / "expenses.csv", newline="", encoding="utf-8") as file:
            con.executemany(
                "INSERT INTO expenses VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    (
                        x["expense_id"],
                        x["employee_id"],
                        x["expense_date"],
                        x["category"],
                        cents(x["amount"]),
                        cents(x["tax"]),
                        cents(x["tip"]),
                        x["currency"],
                        x["description"],
                        int(x["receipt_attached"] == "true"),
                        int(x["attendees"]),
                        x["submitted_date"] or None,
                    )
                    for x in csv.DictReader(file)
                ],
            )
    return con


if __name__ == "__main__":
    con = connect()
    for table in ("employees", "expenses"):
        (count,) = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()
        print(f"{table}: {count} rows")
