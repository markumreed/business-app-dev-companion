"""A fresh database for each test, loaded with the synthetic (fictional) datasets."""

from pathlib import Path

import pytest
from expense_db import connect, load_datasets

DATASETS = Path(__file__).resolve().parents[2] / "datasets"


@pytest.fixture
def db(tmp_path: Path) -> Path:
    path = tmp_path / "expenses.db"
    con = connect(path)
    load_datasets(con, DATASETS)
    con.close()
    return path
