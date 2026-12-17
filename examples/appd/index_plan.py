"""An index, and the query plan before and after it (Appendix D; fictional).

EXPLAIN QUERY PLAN describes how SQLite will run a query without running it.
"""

from practice import connect

con = connect()
QUERY = "SELECT expense_id, expense_date FROM expenses WHERE employee_id = ?"


def plan() -> None:
    for *_, detail in con.execute(f"EXPLAIN QUERY PLAN {QUERY}", ("E-121",)):
        print("  ", detail)


print(QUERY)
print("Before the index:")
plan()
before = con.execute(QUERY, ("E-121",)).fetchall()
with con:
    con.execute("CREATE INDEX expenses_by_employee ON expenses (employee_id)")
print("After CREATE INDEX expenses_by_employee ON expenses (employee_id):")
plan()
after = con.execute(QUERY, ("E-121",)).fetchall()
print(f"Same answer before and after: {before == after} ({len(after)} lines for E-121)")
