"""A save that reports success, shows the record, and loses it (fictional data)."""

import tempfile
from pathlib import Path

from expense_db import add_expense, connect, get_expense, load_datasets
from sample_lines import JUN_DINNER

with tempfile.TemporaryDirectory() as folder:
    db = Path(folder) / "expenses.db"
    con = connect(db)
    # this part is committed
    load_datasets(con, Path(__file__).resolve().parents[2] / "datasets")

    add_expense(con, JUN_DINNER)  # opens a transaction; nothing commits it
    print("Save routine finished without an error.")
    print("Found on the same connection:     ", get_expense(con, "X-1201") is not None)
    con.close()

    con = connect(db)
    print("Found after closing and reopening:", get_expense(con, "X-1201") is not None)
    con.close()
