"""Create, read, update, delete, and the constraints that refuse bad rows
(Appendix D; fictional).

Values are always passed as ? placeholders, never pasted into the SQL text.
"""

import sqlite3

from practice import cents, connect, dollars

con = connect()
LINE = (
    "X-2001",
    "E-121",
    "2027-05-03",
    "meals",
    cents("38.50"),
    cents("2.70"),
    cents("6.00"),
    "USD",
    "Team lunch",
    0,
    1,
    "2027-05-04",
)

with con:
    con.execute(
        "INSERT INTO expenses VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", LINE
    )
print("Create:", con.execute("SELECT COUNT(*) FROM expenses").fetchone()[0], "rows")

row = con.execute(
    "SELECT expense_id, category, amount_cents, receipt_attached FROM expenses"
    " WHERE expense_id = ?",
    ("X-2001",),
).fetchone()
print("Read:  ", row[0], row[1], dollars(row[2]), "receipt:", row[3])

with con:
    changed = con.execute(
        "UPDATE expenses SET receipt_attached = 1 WHERE expense_id = ?", ("X-2001",)
    ).rowcount
print("Update:", changed, "row changed")

with con:
    removed = con.execute(
        "DELETE FROM expenses WHERE expense_id = ?", ("X-2001",)
    ).rowcount
print("Delete:", removed, "row removed")

BAD = [
    ("an employee who doesn't exist", "X-2002", "E-999", 1000),
    ("a negative amount", "X-2003", "E-121", -100),
    ("an ID already used", "X-1001", "E-121", 1000),
]
for problem, expense_id, employee_id, amount in BAD:
    try:
        with con:
            con.execute(
                "INSERT INTO expenses (expense_id, employee_id, expense_date, category,"
                " amount_cents, currency, receipt_attached)"
                " VALUES (?, ?, '2027-05-03', 'meals', ?, 'USD', 0)",
                (expense_id, employee_id, amount),
            )
    except sqlite3.IntegrityError as error:
        print(f"Refused, {problem}: {error}")
