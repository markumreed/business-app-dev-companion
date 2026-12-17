"""Verify a proposed schema by trying to break it: the same bad rows, two schemas."""

import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
SCRIPT = {"assistant": "schema_ai.sql", "v0.5": "schema.sql"}
EMPLOYEE = {
    "assistant": {"employee_id": "E-121", "name": "Ingrid Solberg"},
    "v0.5": {
        "employee_id": "E-121",
        "name": "Ingrid Solberg",
        "role": "employee",
        "region": "Central",
    },
}
# One valid line for each schema. Each check changes one field to something
# the business forbids.
GOOD = {
    "assistant": {
        "expense_id": "X-0920",
        "employee_id": "E-121",
        "employee_name": "Ingrid Solberg",
        "expense_date": "2027-02-03",
        "category": "meals",
        "amount": 42.50,
        "tax": 3.40,
        "tip": 8.00,
        "currency": "USD",
        "receipt": 1,
    },
    "v0.5": {
        "expense_id": "X-0920",
        "employee_id": "E-121",
        "expense_date": "2027-02-03",
        "category": "meals",
        "amount_cents": 4250,
        "tax_cents": 340,
        "tip_cents": 800,
        "currency": "USD",
        "receipt_attached": 1,
        "attendees": 1,
    },
}
CHECKS = [
    ("a negative amount", {"amount": -42.50}, {"amount_cents": -4250}),
    ("an unknown employee", {"employee_id": "E-999"}, {"employee_id": "E-999"}),
    ("a category EP-7 doesn't have", {"category": "golf"}, {"category": "golf"}),
    (
        "a date that doesn't exist",
        {"expense_date": "2027-02-30"},
        {"expense_date": "2027-02-30"},
    ),
    ("text where money belongs", {"amount": "forty"}, {"amount_cents": "forty"}),
]


def insert(con: sqlite3.Connection, table: str, row: dict) -> None:
    marks = ", ".join("?" for _ in row)
    con.execute(
        f"INSERT INTO {table} ({', '.join(row)}) VALUES ({marks})", list(row.values())
    )


def open_schema(name: str) -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript((HERE / SCRIPT[name]).read_text(encoding="utf-8"))
    insert(con, "employees", EMPLOYEE[name])
    return con


def accepts(name: str, change: dict) -> bool:
    try:
        insert(open_schema(name), "expenses", GOOD[name] | change)
    except sqlite3.IntegrityError:
        return False
    return True


def stored_sum(name: str) -> str:
    """Store 0.10 and 0.20 in the money column, and let the database add them."""
    con = open_schema(name)
    column, values = (
        ("amount", (0.10, 0.20)) if name == "assistant" else ("amount_cents", (10, 20))
    )
    for n, value in enumerate(values):
        insert(con, "expenses", GOOD[name] | {"expense_id": f"X-092{n}", column: value})
    (total,) = con.execute(f"SELECT SUM({column}) FROM expenses").fetchone()
    return repr(total) if name == "assistant" else f"{total} cents"


def word(accepted: bool) -> str:
    return "accepts it" if accepted else "refuses it"


if __name__ == "__main__":
    print(f"{'Given ...':<30}{'Assistant':<22}v0.5")
    for label, ai_change, v05_change in CHECKS:
        ai, v05 = accepts("assistant", ai_change), accepts("v0.5", v05_change)
        print(f"{label:<30}{word(ai):<22}{word(v05)}")
    print(
        f"{'0.10 and 0.20, summed':<30}"
        f"{stored_sum('assistant'):<22}{stored_sum('v0.5')}"
    )
