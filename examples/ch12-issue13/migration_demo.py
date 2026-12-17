"""Why CREATE TABLE IF NOT EXISTS cannot change an existing database, and what a
versioned migration does instead (fictional case; a copy of the synthetic data)."""

import sqlite3
import tempfile
from pathlib import Path

from expense_app.storage import SCHEMA, connect, load_datasets
from migrations import migrate, schema_version

HERE = Path(__file__).parent
COPY = (  # a second line from the same card transaction, as a re-run import would
    "INSERT INTO expenses SELECT ?, employee_id, expense_date, category, amount_cents,"
    " tax_cents, tip_cents, currency, description, receipt_attached, attendees,"
    " submitted_date, 'C-55120' FROM expenses WHERE expense_id = 'X-1001'"
)


def has_card_ref(con: sqlite3.Connection) -> str:
    columns = [row[1] for row in con.execute("PRAGMA table_info(expenses)")]
    return "yes" if "card_ref" in columns else "no"


with tempfile.TemporaryDirectory() as folder:
    con = connect(Path(folder) / "expenses.db")  # a v1.1 database, as in production
    load_datasets(con, HERE.parents[1] / "datasets")
    print(
        f"A v1.1 database: user_version {schema_version(con)}; "
        f"card_ref column: {has_card_ref(con)}"
    )

    edited = SCHEMA.read_text(encoding="utf-8").replace(
        "    submitted_date   TEXT",
        "    card_ref         TEXT,\n    submitted_date   TEXT",
    )
    con.executescript(edited)
    print(f"schema.sql edited and run again: card_ref column: {has_card_ref(con)}")

    applied = migrate(con)
    print(
        f"migrate(): applied {applied}; user_version {schema_version(con)}; "
        f"card_ref column: {has_card_ref(con)}"
    )
    print(
        f"migrate() again: applied {migrate(con)}; user_version {schema_version(con)}"
    )

    with con:
        con.execute(COPY, ["X-9001"])
    try:
        with con:
            con.execute(COPY, ["X-9002"])
    except sqlite3.IntegrityError as error:
        print(f"C-55120 stored once; stored again: {error}")
