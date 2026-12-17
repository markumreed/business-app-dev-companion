"""v1.7: versioned changes to the database's tables (fictional case; issue #13).

The database records the number of the last migration it received in SQLite's
user_version, so migrate() applies only the newer ones, in order, each in its own
transaction: a migration is applied completely or not at all. A released migration is
never edited. A change to the tables is a new migration.
"""

import sqlite3
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")

MIGRATIONS: list[tuple[int, str, str]] = [
    (1, "the v1.6 tables", SCHEMA.read_text(encoding="utf-8")),
    (
        2,
        "each card transaction stored once (issue #13)",
        "CREATE TABLE card_transactions (\n"
        "    card_ref   TEXT PRIMARY KEY,\n"
        "    expense_id TEXT NOT NULL UNIQUE REFERENCES expenses (expense_id)\n"
        ") STRICT;\n",
    ),
    (
        3,
        "an approver's waiting requests found without reading every request",
        "CREATE INDEX requests_by_approver\n"
        "    ON approval_requests (approver_id, status);\n",
    ),
]
LATEST = MIGRATIONS[-1][0]


def schema_version(con: sqlite3.Connection) -> int:
    return con.execute("PRAGMA user_version").fetchone()[0]


def migrate(
    con: sqlite3.Connection, migrations: list[tuple[int, str, str]] = MIGRATIONS
) -> list[int]:
    """Apply every migration newer than the database; return their numbers."""
    applied = []
    for number, _, script in migrations:
        if number <= schema_version(con):
            continue
        try:
            con.executescript(
                f"BEGIN;\n{script}\nPRAGMA user_version = {number};\nCOMMIT;"
            )
        except sqlite3.Error:
            if con.in_transaction:
                con.rollback()
            raise
        applied.append(number)
    return applied
