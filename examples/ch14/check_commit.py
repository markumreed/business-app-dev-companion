"""Used by bisect_demo.py: is the defect present at the commit git has checked out?

Runs the import of the checked-out code (the current directory) on one feed v2 line
and exits 0 (good) or 1 (bad), as git bisect run expects. Appends the commit and
its verdict to a log.
"""

import json
import subprocess
import sys
import tempfile
from datetime import date
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, ".")  # the commit's own expense_app

from expense_app.domain import Rate  # noqa: E402
from expense_app.nightly_import import run_import  # noqa: E402
from expense_app.policy_source import load_policies  # noqa: E402
from expense_app.storage import connect, load_datasets  # noqa: E402

defect, log = sys.argv[1], Path(sys.argv[2])
LINES = {
    "D-1": (
        'C-60407,E-115,2027-05-06,lodging,480.00,0.00,EUR,"Hotel, Lyon"',
        "approval REQUIRED",
    ),
    "D-2": (
        'C-60405,E-114,2027-05-11,client_entertainment,470.00,40.00,USD,"Dinner"',
        "470.00 USD = 470.00 USD",
    ),
}
TABLE = json.loads((HERE / "bank_rates.json").read_text(encoding="utf-8"))


class PublishedRates:
    def rate_for(self, currency: str, on: date) -> Rate:
        return Rate(currency, on, Decimal(TABLE[currency][on.isoformat()]))


row, correct = LINES[defect]
with tempfile.TemporaryDirectory() as tmp:
    feed = Path(tmp) / "feed.csv"
    header = "card_ref,employee_id,date,category,charged,gratuity,currency,description"
    feed.write_text(f"{header}\n{row}\n", encoding="utf-8")
    con = connect(Path(tmp) / "check.db")
    load_datasets(con, HERE.parents[1] / "datasets")
    report, _ = run_import(
        feed, con, load_policies(HERE / "policies"), PublishedRates()
    )
good = correct in report[0]
subject = subprocess.run(
    ["git", "log", "-1", "--format=%s"], capture_output=True, text=True
)
with log.open("a", encoding="utf-8") as out:
    out.write(f"  {'good' if good else 'bad ':<5}{subject.stdout.strip()}\n")
sys.exit(0 if good else 1)
