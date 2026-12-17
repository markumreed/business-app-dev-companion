"""Step 5: trace what v1.2.1 compares, using the DEBUG messages its
import already writes.

Logging is off unless configured; here it is switched on, sent to the
screen, for two lines.
"""

import json
import logging
import sys
import tempfile
from datetime import date
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "before"))  # the preserved v1.2.1

from expense_app.domain import Rate  # noqa: E402
from expense_app.nightly_import import run_import  # noqa: E402
from expense_app.policy_source import load_policies  # noqa: E402
from expense_app.storage import connect, load_datasets  # noqa: E402
from runs import FIELDS  # noqa: E402

TABLE = json.loads((HERE / "bank_rates.json").read_text(encoding="utf-8"))
ROWS = [
    'C-60407,E-115,2027-05-06,lodging,480.00,0.00,EUR,"Hotel, Lyon"',
    'C-60405,E-114,2027-05-11,client_entertainment,470.00,40.00,USD,"Client dinner"',
]


class PublishedRates:
    def rate_for(self, currency: str, on: date) -> Rate:
        return Rate(currency, on, Decimal(TABLE[currency][on.isoformat()]))


if __name__ == "__main__":
    shown = "%(levelname)s %(name)s: %(message)s"
    logging.basicConfig(stream=sys.stdout, level=logging.DEBUG, format=shown)
    with tempfile.TemporaryDirectory() as tmp:
        feed = Path(tmp) / "feed.csv"
        feed.write_text("\n".join([FIELDS, *ROWS]) + "\n", encoding="utf-8")
        con = connect(Path(tmp) / "trace.db")
        load_datasets(con, HERE.parents[1] / "datasets")
        report, _ = run_import(
            feed, con, load_policies(HERE / "policies"), PublishedRates()
        )
        print(*report, sep="\n")
