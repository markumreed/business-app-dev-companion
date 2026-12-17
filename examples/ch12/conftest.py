"""Test fixtures: a fresh database, the policy, and a running fake of the bank's API."""

import sqlite3
from collections.abc import Iterator
from pathlib import Path

import pytest
from expense_app.policy import PolicySchedule
from expense_app.policy_source import load_policies
from expense_app.storage import connect, load_datasets
from fake_bank import FakeBank, running

HERE = Path(__file__).parent
DATASETS = HERE.parents[1] / "datasets"


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    path = tmp_path / "expenses.db"
    con = connect(path)
    load_datasets(con, DATASETS)
    con.close()
    return path


@pytest.fixture
def con(db_path: Path) -> Iterator[sqlite3.Connection]:
    con = connect(db_path)
    yield con
    con.close()


@pytest.fixture
def policy() -> PolicySchedule:
    return load_policies(HERE / "policies")


@pytest.fixture
def bank() -> Iterator[tuple[FakeBank, str]]:
    fake = FakeBank()
    with running(fake) as url:
        yield fake, url
