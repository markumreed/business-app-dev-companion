"""A throwaway copy of the application's data for usability sessions and
demos (fictional case).

Sessions never touch real records: each one gets a fresh database loaded
from the synthetic datasets, the EP-7 policy files, and the bank's published
rates read from a file.
"""

import json
import sqlite3
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from decimal import Decimal
from pathlib import Path

from expense_app.domain import Rate
from expense_app.policy import PolicySchedule
from expense_app.policy_source import load_policies
from expense_app.storage import connect, load_datasets

HERE = Path(__file__).resolve().parent
TABLE = json.loads((HERE / "bank_rates.json").read_text(encoding="utf-8"))


class PublishedRates:
    def rate_for(self, currency: str, on: date) -> Rate:
        return Rate(currency, on, Decimal(TABLE[currency][on.isoformat()]))


@contextmanager
def session_copy() -> Iterator[
    tuple[sqlite3.Connection, PolicySchedule, PublishedRates]
]:
    with tempfile.TemporaryDirectory() as tmp:
        con = connect(Path(tmp) / "session.db")
        load_datasets(con, HERE.parents[1] / "datasets")
        try:
            yield con, load_policies(HERE / "policies"), PublishedRates()
        finally:
            con.close()
