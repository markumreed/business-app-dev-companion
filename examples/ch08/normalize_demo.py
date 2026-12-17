"""One fact in one place (Chapter 8): a flat table's update anomaly, and the fix."""

import sqlite3

# A flat table like the spreadsheets Kestrel Ridge used before the application
# (fictional). Every row repeats who the employee is and who manages them.
FLAT = [
    (
        "X-0911",
        "E-121",
        "Ingrid Solberg",
        "E-104",
        "Rafael Domínguez",
        "2027-01-12",
        "lodging",
    ),
    (
        "X-0912",
        "E-121",
        "Ingrid Solberg",
        "E-104",
        "Rafael Domínguez",
        "2027-02-03",
        "meals",
    ),
    (
        "X-0913",
        "E-121",
        "Ingrid Solberg",
        "E-104",
        "Rafael Domínguez",
        "2027-03-07",
        "airfare",
    ),
]

con = sqlite3.connect(":memory:")
con.execute(
    "CREATE TABLE flat (expense_id TEXT PRIMARY KEY, employee_id TEXT, "
    "employee_name TEXT, "
    "manager_id TEXT, manager_name TEXT, expense_date TEXT, category TEXT)"
)
con.executemany("INSERT INTO flat VALUES (?, ?, ?, ?, ?, ?, ?)", FLAT)


def managers_in_flat() -> list[str]:
    rows = con.execute(
        "SELECT DISTINCT manager_name FROM flat WHERE employee_id = 'E-121'"
    )
    return sorted(name for (name,) in rows)


print(f"Flat table, before:          E-121's manager is {managers_in_flat()}")

# Suppose Ingrid moves to Aisha Rahman's team, and the update reaches only
# the row being edited.
con.execute(
    "UPDATE flat SET manager_id = 'E-103', manager_name = 'Aisha Rahman' "
    "WHERE expense_id = 'X-0913'"
)
print(f"Flat table, after one edit:  E-121's manager is {managers_in_flat()}")

# Normalized: each fact is stored once, in the table about the thing it describes.
con.executescript("""
    CREATE TABLE employees (employee_id TEXT PRIMARY KEY, name TEXT, manager_id TEXT);
    CREATE TABLE expenses (expense_id TEXT PRIMARY KEY, employee_id TEXT,
                           expense_date TEXT, category TEXT);
    INSERT INTO employees VALUES ('E-103', 'Aisha Rahman', 'E-102'),
                                 ('E-104', 'Rafael Domínguez', 'E-102'),
                                 ('E-121', 'Ingrid Solberg', 'E-104');
    INSERT INTO expenses
        SELECT expense_id, employee_id, expense_date, category FROM flat;
    UPDATE employees SET manager_id = 'E-103' WHERE employee_id = 'E-121';
""")
managers = con.execute("""
    SELECT DISTINCT m.name FROM expenses AS x
    JOIN employees AS e ON e.employee_id = x.employee_id
    JOIN employees AS m ON m.employee_id = e.manager_id
    WHERE x.employee_id = 'E-121'""").fetchall()
print(
    f"Normalized, after one edit:  E-121's manager is {[name for (name,) in managers]}"
)
