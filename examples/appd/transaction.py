"""Transactions: an approval and its audit entry are saved together or not at all
(Appendix D; fictional).

X-1042 ($500.00) and X-1063 ($500.01) need approval under rule 7.2 (decision A1).
"""

import sqlite3

from practice import connect

con = connect()
POLICY = "EP-7 rev. 2027-03-22"
with con:
    con.executemany(
        "INSERT INTO approval_requests (request_id, expense_id, approver_id,"
        " policy_version) VALUES (?, ?, ?, ?)",
        [
            ("AR-0001", "X-1042", "E-103", POLICY),
            ("AR-0002", "X-1063", "E-104", POLICY),
        ],
    )


def approve(request_id: str, actor_id: str, at: str) -> None:
    """Both changes in one transaction: `with con` commits, or rolls back on error."""
    with con:
        con.execute(
            "UPDATE approval_requests SET status = 'approved', decided_at = ?"
            " WHERE request_id = ?",
            (at, request_id),
        )
        con.execute(
            "INSERT INTO audit_log (recorded_at, actor_id, action, request_id)"
            " VALUES (?, ?, 'approved', ?)",
            (at, actor_id, request_id),
        )


def report(request_id: str) -> None:
    (status,) = con.execute(
        "SELECT status FROM approval_requests WHERE request_id = ?", (request_id,)
    ).fetchone()
    (entries,) = con.execute("SELECT COUNT(*) FROM audit_log").fetchone()
    print(f"{request_id}: {status}; audit entries in total: {entries}")


approve("AR-0001", "E-103", "2027-05-03T10:15")
report("AR-0001")
try:
    approve("AR-0002", "E-999", "2027-05-03T10:20")  # no such employee
except sqlite3.IntegrityError as error:
    print("AR-0002 refused:", error)
report("AR-0002")

print("The same, in SQL:")
con.isolation_level = None  # Python stops managing transactions; SQL does
for statement in (
    "BEGIN",
    "UPDATE approval_requests SET status = 'rejected' WHERE request_id = 'AR-0002'",
    "ROLLBACK",
):
    print("  ", statement)
    con.execute(statement)
report("AR-0002")
