"""Run the CR-12 acceptance scenarios on the assistant's change (fictional case)."""

import tempfile
from decimal import Decimal
from pathlib import Path

from ai_cr12_change import assistant_schedule
from expense_app.csv_io import parse_employee, read_rows
from expense_app.services import Rejected, submit_expense
from expense_app.storage import add_employee, connect
from scenarios import SCENARIOS

DATASETS = Path(__file__).parents[2] / "datasets"

with tempfile.TemporaryDirectory() as tmp:
    con = connect(Path(tmp) / "check.db")
    with con:
        for row in read_rows(DATASETS / "employees.csv"):
            add_employee(con, parse_employee(row))
    failures = 0
    print(f"{'Scenario':<39}{'CR-12 requires':<17}assistant's code")
    for label, who, category, amount, day, expected in SCENARIOS:
        try:
            r = submit_expense(
                con, assistant_schedule(), None, who, day, category, Decimal(amount)
            )
            got = f"approval {r.request.approver_id}" if r.request else "no approval"
        except Rejected:
            got = "refused"
        if got != expected:
            failures += 1
            print(f"{label:<39}{expected:<17}{got}")
    print(f"{failures} of {len(SCENARIOS)} scenarios fail.")
