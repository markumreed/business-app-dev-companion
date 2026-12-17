"""Test fixtures: a fresh database, the policy, the bank's rates, a fake of its API."""

import json
import sqlite3
from collections.abc import Iterator
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from expense_app.domain import Employee, Rate
from expense_app.policy import PolicySchedule
from expense_app.policy_source import load_policies
from expense_app.storage import connect, get_employee, load_datasets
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


class PublishedRates:
    """The fictional bank's published rates, read from its file: no network (v1.2)."""

    def __init__(self) -> None:
        self.table = json.loads((HERE / "bank_rates.json").read_text(encoding="utf-8"))

    def rate_for(self, currency: str, on: date) -> Rate:
        return Rate(currency, on, Decimal(self.table[currency][on.isoformat()]))


@pytest.fixture
def published_rates() -> PublishedRates:
    return PublishedRates()


@pytest.fixture
def mei(con: sqlite3.Connection) -> Employee:
    """Mei Chen (E-117, West), signed in (v1.6)."""
    return get_employee(con, "E-117")
