"""Versioned changes to the expense database's tables (fictional case).

Each migration has a number. The database records the number of the last one it
received in SQLite's user_version, so migrate() applies only the newer ones, in
order, each in its own transaction: a migration is applied completely or not at all.
"""

import sqlite3

from expense_app.storage import SCHEMA

MIGRATIONS: list[tuple[int, str, str]] = [
    (1, "the v1.1 tables", SCHEMA.read_text(encoding="utf-8")),
    (
        2,
        "card_ref: each card transaction stored once (issue #13)",
        "ALTER TABLE expenses ADD COLUMN card_ref TEXT;\n"
        "CREATE UNIQUE INDEX expenses_card_ref ON expenses (card_ref);\n",
    ),
]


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
