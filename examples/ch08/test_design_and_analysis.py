"""Tests for Chapter 8's normalization, injection, ORM, pandas, and schema examples."""

import sqlite3
import tempfile
from decimal import Decimal
from pathlib import Path

import pandas as pd
import pytest
from expense_db import connect, from_cents, load_datasets, to_cents
from expense_model import ExpensePolicy

DATASETS = Path(__file__).resolve().parents[2] / "datasets"
POLICY = ExpensePolicy(version="EP-7 rev. 2027-03-22")


@pytest.fixture(scope="module")
def con() -> sqlite3.Connection:
    con = connect(":memory:")
    load_datasets(con, DATASETS)
    return con


def sql_approval_ids(con: sqlite3.Connection, policy: ExpensePolicy) -> list[str]:
    total = "amount_cents + tax_cents + tip_cents"
    rows = con.execute(
        f"SELECT expense_id FROM expenses WHERE currency = 'USD' AND {total} "
        f">= ? ORDER BY {total}",
        (to_cents(policy.approval_limit),),
    )
    return [key for (key,) in rows]


def test_normalized_tables_give_one_answer_after_one_edit(capsys):
    import normalize_demo  # noqa: F401  (the demo runs on import)

    lines = capsys.readouterr().out.splitlines()
    assert lines[1].endswith("['Aisha Rahman', 'Rafael Domínguez']")  # the anomaly
    assert lines[2].endswith("['Aisha Rahman']")  # the fix


def test_injection_reads_every_line_and_placeholders_stop_it(capsys):
    import injection_demo

    capsys.readouterr()
    typed = "E-121' OR '1'='1"
    total = injection_demo.con.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
    assert len(injection_demo.my_lines_unsafe(typed)) == total
    assert injection_demo.my_lines(typed) == []
    assert injection_demo.my_lines("E-121") == injection_demo.my_lines_unsafe("E-121")


def test_the_orm_and_sql_agree_on_which_lines_need_approval(con):
    from orm_demo import needing_approval
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "copy.db"
        con.execute(f"VACUUM INTO '{path}'")
        for limit in ("500.00", "250.00"):
            policy = ExpensePolicy(version="test", approval_limit=Decimal(limit))
            with Session(create_engine(f"sqlite:///{path}")) as session:
                orm_ids = [
                    line.expense_id for line in needing_approval(session, policy)
                ]
            assert orm_ids == sql_approval_ids(con, policy)


def test_pandas_category_totals_match_sql_exactly(con):
    lines = pd.read_sql_query(
        "SELECT category, amount_cents + tax_cents + tip_cents AS cents FROM expenses "
        "WHERE currency = 'USD'",
        con,
    )
    from_pandas = {
        k: from_cents(int(v))
        for k, v in lines.groupby("category")["cents"].sum().items()
    }
    from_sql = {
        category: from_cents(cents)
        for category, cents in con.execute(
            "SELECT category, SUM(amount_cents + tax_cents + tip_cents) FROM expenses "
            "WHERE currency = 'USD' GROUP BY category"
        )
    }
    assert from_pandas == from_sql


def test_float_totals_from_read_csv_do_not_all_match(con):
    raw = pd.read_csv(DATASETS / "expenses.csv")
    assert raw["amount"].dtype == "float64"  # the guess the chapter warns about
    usd = raw[raw["currency"] == "USD"]
    floats = (usd["amount"] + usd["tax"] + usd["tip"]).groupby(usd["category"]).sum()
    exact = dict(
        con.execute(
            "SELECT category, SUM(amount_cents + tax_cents + tip_cents) FROM expenses "
            "WHERE currency = 'USD' GROUP BY category"
        ).fetchall()
    )
    mismatched = [
        c for c in exact if Decimal(repr(float(floats[c]))) != from_cents(exact[c])
    ]
    assert mismatched  # at least one category fails to reconcile


def test_the_assistant_schema_accepts_every_bad_row_and_v05_refuses_them():
    from schema_check import CHECKS, accepts

    for _, ai_change, v05_change in CHECKS:
        assert accepts("assistant", ai_change)
        assert not accepts("v0.5", v05_change)
    assert accepts("assistant", {}) and accepts("v0.5", {})  # the good rows are good


def test_v05_money_sums_exactly_and_the_assistant_schema_does_not():
    from schema_check import stored_sum

    assert stored_sum("assistant") == "0.30000000000000004"
    assert stored_sum("v0.5") == "30 cents"
