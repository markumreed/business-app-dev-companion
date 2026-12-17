"""Record an approval and its audit entry, with a failure between (fictional data)."""

import sqlite3
from contextlib import suppress
from pathlib import Path

from expense_db import add_request, connect, load_datasets
from expense_model import ApprovalRequest

DATASETS = Path(__file__).resolve().parents[2] / "datasets"
APPROVE = (
    "UPDATE approval_requests SET status = 'approved', decided_at = ? "
    "WHERE request_id = ?"
)
AUDIT = (
    "INSERT INTO audit_log (recorded_at, actor_id, action, request_id) "
    "VALUES (?, ?, ?, ?)"
)
WHEN = "2027-04-07T10:30:00"


def connection_lost() -> None:
    raise ConnectionError("connection lost before the audit entry was written")


def in_two_saves(con: sqlite3.Connection) -> None:
    con.execute(APPROVE, (WHEN, "R-0042"))
    con.commit()
    connection_lost()
    con.execute(AUDIT, (WHEN, "E-103", "approved", "R-0042"))
    con.commit()


def in_one_transaction(con: sqlite3.Connection) -> None:
    with con:
        con.execute(APPROVE, (WHEN, "R-0042"))
        connection_lost()
        con.execute(AUDIT, (WHEN, "E-103", "approved", "R-0042"))


for label, approve in (
    ("Two separate saves:", in_two_saves),
    ("One transaction:", in_one_transaction),
):
    con = connect(":memory:")
    load_datasets(con, DATASETS)
    with con:
        add_request(
            con, ApprovalRequest("R-0042", "X-1042", "E-103", "EP-7 rev. 2027-03-22")
        )
    # the failure happens; what matters is what was saved
    with suppress(ConnectionError):
        approve(con)
    status = con.execute("SELECT status FROM approval_requests").fetchone()[0]
    entries = con.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0]
    print(f"{label:<20} request is {status}, audit entries: {entries}")
