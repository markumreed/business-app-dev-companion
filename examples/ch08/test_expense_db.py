"""SQLite store tests: exact money, integrity rules, transactions, persistence."""

import sqlite3
import subprocess
import sys
from dataclasses import replace
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import pytest
from csv_io import parse_expense, read_rows
from expense_db import (
    add_expense,
    add_request,
    connect,
    get_expense,
    load_datasets,
    record_decision,
    to_cents,
)
from expense_model import ApprovalRequest, ExpensePolicy
from sample_lines import JUN_DINNER
from sql_queries import needing_approval

HERE = Path(__file__).parent
DATASETS = HERE.parents[1] / "datasets"


@pytest.fixture
def con() -> sqlite3.Connection:
    connection = connect(":memory:")
    load_datasets(connection, DATASETS)
    return connection


def test_every_line_comes_back_exactly(con: sqlite3.Connection) -> None:
    for row in read_rows(DATASETS / "expenses.csv"):
        assert get_expense(con, row["expense_id"]) == parse_expense(row)


def test_fractions_of_a_cent_are_refused() -> None:
    with pytest.raises(ValueError):
        to_cents(Decimal("19.999"))


@pytest.mark.parametrize(
    "change",
    [
        {"expense_id": "X-1001"},  # identifier already used
        {"employee_id": "E-999"},  # no such employee
    ],
)
def test_integrity_rules_refuse_bad_records(
    con: sqlite3.Connection, change: dict
) -> None:
    bad = replace(JUN_DINNER, **change)
    with pytest.raises(sqlite3.IntegrityError):
        add_expense(con, bad)


def test_the_database_refuses_an_impossible_date(con: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        con.execute(
            "UPDATE expenses SET expense_date = '2027-02-30' WHERE "
            "expense_id = 'X-1001'"
        )


def test_a_decision_is_recorded_once_with_its_audit_entry(
    con: sqlite3.Connection,
) -> None:
    request = ApprovalRequest("R-0042", "X-1042", "E-103", "test")
    with con:
        add_request(con, request)
    request.approve(by="E-103", at=datetime(2027, 4, 7, 10, 30))
    record_decision(con, request)
    with pytest.raises(ValueError):
        record_decision(con, request)  # already decided in the database
    assert con.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0] == 1


def test_sql_report_agrees_with_the_policy_object(con: sqlite3.Connection) -> None:
    policy = ExpensePolicy(version="test")
    lines = [parse_expense(row) for row in read_rows(DATASETS / "expenses.csv")]
    expected = {
        x.expense_id
        for x in lines
        if x.currency == "USD" and policy.requires_approval(x)
    }
    assert {row[0] for row in needing_approval(policy)} == expected


def run(*args: str) -> str:
    program = [sys.executable, str(HERE / "save_close_reopen.py"), *args]
    return subprocess.run(program, capture_output=True, text=True, check=True).stdout


def test_saved_line_survives_close_and_reopen_in_a_new_program(tmp_path: Path) -> None:
    db = tmp_path / "expenses.db"
    run("save", str(db))
    assert "Identical to what was saved: True" in run("retrieve", str(db))


def test_an_uncommitted_save_is_lost(tmp_path: Path) -> None:
    con = connect(tmp_path / "expenses.db")
    load_datasets(con, DATASETS)
    add_expense(con, JUN_DINNER)
    con.close()
    assert get_expense(connect(tmp_path / "expenses.db"), "X-1201") is None
