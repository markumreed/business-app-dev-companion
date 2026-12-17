"""Tests for reading, checking, and saving expense data as CSV and JSON (fictional)."""

from datetime import date
from decimal import Decimal
from pathlib import Path

import json_store
import json_store_ai
from csv_io import duplicates, parse_employee, parse_expense, problems_in, read_rows
from expense_model import ExpensePolicy
from sample_lines import HOTEL

HERE = Path(__file__).parent
DATASETS = HERE.parents[1] / "datasets"
EMPLOYEES = read_rows(DATASETS / "employees.csv")
EXPENSES = read_rows(DATASETS / "expenses.csv")
KNOWN = {row["employee_id"] for row in EMPLOYEES}


def test_every_dataset_row_is_valid_and_unique() -> None:
    assert (len(EMPLOYEES), len(EXPENSES)) == (30, 200)
    assert all(problems_in(row, KNOWN) == [] for row in EXPENSES)
    assert duplicates(EXPENSES) == []
    assert len({parse_employee(row) for row in EMPLOYEES}) == 30


def test_planted_boundary_lines_are_present() -> None:
    lines = {row["expense_id"]: parse_expense(row) for row in EXPENSES}
    totals = {
        key: str(lines[key].total_paid)
        for key in ("X-1017", "X-1042", "X-1063", "X-1088", "X-1101")
    }
    assert totals == {
        "X-1017": "499.99",
        "X-1042": "500.00",
        "X-1063": "500.01",
        "X-1088": "75.00",
        "X-1101": "75.01",
    }
    days = [
        (lines[k].submitted_date - lines[k].expense_date).days
        for k in ("X-1005", "X-1006", "X-1007")
    ]
    assert days == [59, 60, 61]


def test_legacy_export_problems_are_all_found() -> None:
    rows = read_rows(HERE / "legacy_export.csv")
    flagged = {row["expense_id"] for row in rows if problems_in(row, KNOWN)}
    assert flagged == {
        "X-0902",
        "X-0903",
        "X-0904",
        "X-0905",
        "X-0909",
        "X-0910",
        "X-0911",
        "X-0912",
        "X-0913",
    }
    assert duplicates(rows) == [
        "X-0906: expense_id used twice",
        "X-0907 and X-0908: same employee, date, category, and amounts",
    ]


def test_json_round_trip_is_exact_for_every_line(tmp_path: Path) -> None:
    lines = [parse_expense(row) for row in EXPENSES]
    json_store.save(tmp_path / "expenses.json", lines)
    assert json_store.load(tmp_path / "expenses.json") == lines


def test_the_ai_routine_changes_a_decision_after_reopening(tmp_path: Path) -> None:
    policy = ExpensePolicy(version="test")
    json_store_ai.save(tmp_path / "ai.json", [HOTEL])
    reopened = json_store_ai.load(tmp_path / "ai.json")[0]
    assert policy.requires_approval(HOTEL) and not policy.requires_approval(reopened)
    assert reopened.total_paid != Decimal("500.00")
    assert reopened.expense_date == date(2027, 3, 12)
