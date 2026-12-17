"""How SQLite finds an approver's waiting requests, without and with migration 3's
index, in a company-scale database (fictional case; synthetic data from scale.py)."""

import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path

from scale import build, without_index

QUERY = (
    "SELECT request_id FROM approval_requests "
    "WHERE approver_id = ? AND status = 'pending' ORDER BY request_id"
)


def plan(path: Path) -> list[str]:
    with closing(sqlite3.connect(path)) as con:
        rows = con.execute(f"EXPLAIN QUERY PLAN {QUERY}", ("E-103",)).fetchall()
    return [detail for *_, detail in rows]


with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "company.db"
    sizes = build(path)
    print(f"{sizes['people']} people, {sizes['lines']:,} lines, "
          f"{sizes['requests']:,} requests")  # fmt: skip
    with_index = plan(path)
    without_index(path)
    print("Without the index:", *plan(path), sep="\n  ")
    print("With the index:", *with_index, sep="\n  ")
