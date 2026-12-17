"""The migration runner: new and existing databases, repeats, and failures."""

import sqlite3
from pathlib import Path

import pytest
from expense_app.storage import SCHEMA, connect
from migrations import MIGRATIONS, migrate, schema_version


def columns(con: sqlite3.Connection) -> list[str]:
    return [row[1] for row in con.execute("PRAGMA table_info(expenses)")]


def test_a_new_database_receives_every_migration(tmp_path: Path) -> None:
    con = sqlite3.connect(tmp_path / "new.db")
    assert migrate(con) == [1, 2]
    assert schema_version(con) == 2
    assert "card_ref" in columns(con)


def test_an_existing_database_is_upgraded_and_keeps_its_lines(db_path: Path) -> None:
    con = connect(db_path)
    before = con.execute("SELECT count(*) FROM expenses").fetchone()[0]
    assert migrate(con) == [1, 2]
    after = con.execute("SELECT count(*), count(card_ref) FROM expenses").fetchone()
    assert after == (before, 0)  # every line kept; none has a card reference yet


def test_editing_the_schema_file_does_not_change_an_existing_table(
    db_path: Path,
) -> None:
    con = connect(db_path)
    edited = SCHEMA.read_text(encoding="utf-8").replace(
        "    submitted_date   TEXT",
        "    card_ref         TEXT,\n    submitted_date   TEXT",
    )
    con.executescript(edited)
    assert "card_ref" not in columns(con)


def test_a_second_run_applies_nothing(db_path: Path) -> None:
    con = connect(db_path)
    migrate(con)
    assert migrate(con) == []
    assert schema_version(con) == 2


def test_a_failing_migration_leaves_no_trace(db_path: Path) -> None:
    con = connect(db_path)
    migrate(con)
    broken = MIGRATIONS + [
        (3, "broken", "ALTER TABLE expenses ADD COLUMN note TEXT;\nDROP TABLE nowhere;")
    ]
    with pytest.raises(sqlite3.OperationalError):
        migrate(con, broken)
    assert schema_version(con) == 2
    assert "note" not in columns(con)


def test_a_card_transaction_is_stored_once_and_typed_lines_need_no_reference(
    db_path: Path,
) -> None:
    con = connect(db_path)
    migrate(con)
    with con:
        con.execute(
            "UPDATE expenses SET card_ref = 'C-55120' WHERE expense_id = 'X-1001'"
        )
    with pytest.raises(sqlite3.IntegrityError), con:
        con.execute(
            "UPDATE expenses SET card_ref = 'C-55120' WHERE expense_id = 'X-1002'"
        )
    nulls = con.execute("SELECT count(*) FROM expenses WHERE card_ref IS NULL")
    assert nulls.fetchone()[0] > 1  # many lines without a reference are allowed
