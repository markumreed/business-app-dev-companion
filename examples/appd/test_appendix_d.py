"""Checks for Appendix D's claims, against oracles computed from the CSV files."""

import csv
import subprocess
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import pytest
from practice import DATASETS, cents, connect, dollars

HERE = Path(__file__).parent


def output(name: str) -> str:
    result = subprocess.run(
        [sys.executable, f"{name}.py"], cwd=HERE, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


def rows(name: str) -> list[dict[str, str]]:
    with open(DATASETS / f"{name}.csv", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


@pytest.mark.parametrize("text", ["0.00", "0.01", "38.50", "500.00", "4321.09"])
def test_cents_round_trip(text: str) -> None:
    assert dollars(cents(text)) == Decimal(text)
    assert str(dollars(cents(text))) == text


def test_practice_database_holds_every_row_with_foreign_keys_on() -> None:
    con = connect()
    assert con.execute("SELECT COUNT(*) FROM employees").fetchone()[0] == 30
    assert con.execute("SELECT COUNT(*) FROM expenses").fetchone()[0] == 200
    assert con.execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_constraints_refuse_the_three_bad_rows() -> None:
    text = output("crud")
    assert (
        "Refused, an employee who doesn't exist: FOREIGN KEY constraint failed" in text
    )
    assert "CHECK constraint failed: amount_cents >= 0" in text
    assert "UNIQUE constraint failed: expenses.expense_id" in text


def test_region_totals_match_a_decimal_sum_of_the_csv() -> None:
    region = {e["employee_id"]: e["region"] for e in rows("employees")}
    totals: dict[str, Decimal] = defaultdict(Decimal)
    for x in rows("expenses"):
        if x["currency"] == "USD":
            totals[region[x["employee_id"]]] += (
                Decimal(x["amount"]) + Decimal(x["tax"]) + Decimal(x["tip"])
            )
    text = output("queries")
    for name, total in totals.items():
        assert f"{total:>10}" in text.split(name, 1)[1].splitlines()[0]


def test_employees_with_no_lines_match_the_csv() -> None:
    submitted = {x["employee_id"] for x in rows("expenses")}
    none = sorted(
        e["employee_id"] for e in rows("employees") if e["employee_id"] not in submitted
    )
    assert f"{len(none)} employees: {', '.join(none)}" in output("queries")


def test_largest_lodging_line_needs_approval_at_exactly_500() -> None:
    first = output("queries").splitlines()[1].split()
    assert first[0] == "X-1042" and Decimal(first[2]) == Decimal("500.00")
    assert Decimal(first[2]) >= Decimal("500.00")  # decision A1: or more


def test_failed_transaction_leaves_nothing_behind() -> None:
    lines = output("transaction").splitlines()
    assert lines[0] == "AR-0001: approved; audit entries in total: 1"
    assert lines[2] == "AR-0002: pending; audit entries in total: 1"
    assert lines[-1] == "AR-0002: pending; audit entries in total: 1"


def test_index_changes_the_plan_not_the_answer() -> None:
    text = output("index_plan")
    before, after = text.split("After CREATE INDEX")
    assert "SCAN expenses" in before and "SEARCH expenses USING INDEX" in after
    assert "Same answer before and after: True" in text
