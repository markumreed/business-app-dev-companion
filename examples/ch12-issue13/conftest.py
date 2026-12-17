"""Test fixture for the issue #13 branch: a v1.1 database with the synthetic data."""

from pathlib import Path

import pytest
from expense_app.storage import connect, load_datasets

DATASETS = Path(__file__).parents[2] / "datasets"


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    path = tmp_path / "expenses.db"
    con = connect(path)
    load_datasets(con, DATASETS)
    con.close()
    return path
