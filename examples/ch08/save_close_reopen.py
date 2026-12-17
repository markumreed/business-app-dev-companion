"""Save, close, reopen, retrieve: saving and retrieving are separate programs."""

import subprocess
import sys
import tempfile
from pathlib import Path

from expense_db import add_expense, connect, get_expense, load_datasets
from sample_lines import JUN_DINNER

DATASETS = Path(__file__).resolve().parents[2] / "datasets"


def save(db: Path) -> None:
    con = connect(db)
    load_datasets(con, DATASETS)
    with con:
        add_expense(con, JUN_DINNER)
    con.close()
    print("Saved X-1201 and closed the database.")


def retrieve(db: Path) -> None:
    con = connect(db)
    line = get_expense(con, "X-1201")
    con.close()
    print(
        f"{line.expense_id}: {line.category}, {line.expense_date}, "
        f"total {line.total_paid}, submitted {line.submitted_date}"
    )
    print("Identical to what was saved:", line == JUN_DINNER)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        {"save": save, "retrieve": retrieve}[sys.argv[1]](Path(sys.argv[2]))
    else:
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "expenses.db"
            for step in ("save", "retrieve"):
                program = [sys.executable, __file__, step, str(db)]
                result = subprocess.run(
                    program, capture_output=True, text=True, check=True
                )
                for line in result.stdout.splitlines():
                    print(f"[{step} program] {line}")
