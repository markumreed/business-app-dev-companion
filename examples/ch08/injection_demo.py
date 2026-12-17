"""SQL injection, on a throwaway in-memory copy of synthetic data (no real records)."""

from pathlib import Path

from expense_db import connect, load_datasets

DATASETS = Path(__file__).resolve().parents[2] / "datasets"
con = connect(":memory:")  # a throwaway copy, gone when the program ends
load_datasets(con, DATASETS)


def my_lines_unsafe(employee_id: str) -> list[str]:
    # Don't: the typed text becomes part of the SQL itself.
    sql = f"SELECT expense_id FROM expenses WHERE employee_id = '{employee_id}'"
    return [key for (key,) in con.execute(sql)]


def my_lines(employee_id: str) -> list[str]:
    # Do: the typed text is passed as a value, so it can never change the statement.
    sql = "SELECT expense_id FROM expenses WHERE employee_id = ?"
    return [key for (key,) in con.execute(sql, (employee_id,))]


typed = "E-121' OR '1'='1"
print(f"Unsafe, given E-121:     {len(my_lines_unsafe('E-121')):>3} lines")
print(
    f"Unsafe, given {typed}: {len(my_lines_unsafe(typed)):>3} lines (every employee's)"
)
print(
    f"  The SQL it ran: SELECT expense_id FROM expenses WHERE employee_id = '{typed}'"
)
print(f"Safe, given {typed}:   {len(my_lines(typed)):>3} lines")
