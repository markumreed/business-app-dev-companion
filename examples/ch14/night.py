"""Run one version's nightly import on a feed, in a fresh database; print
one JSON line per row.

    python night.py before card_feed_2027-05-12.csv     v1.2.1, as it ran on May 12
    python night.py . card_feed_2027-05-12.csv          v1.3

Each version has its own expense_app package, so each runs in its own process
(see Chapter 12's decide.py). Rates come from the bank's published file, so
no network is needed.
"""

import json
import sys
import tempfile
from datetime import date
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
version, feed = HERE / sys.argv[1], HERE / sys.argv[2]
sys.path.insert(0, str(version))

from expense_app.domain import Rate  # noqa: E402  (the version's own package)
from expense_app.nightly_import import run_import  # noqa: E402
from expense_app.policy_source import load_policies  # noqa: E402
from expense_app.storage import connect, get_expense, load_datasets  # noqa: E402

TABLE = json.loads((HERE / "bank_rates.json").read_text(encoding="utf-8"))


class PublishedRates:
    def rate_for(self, currency: str, on: date) -> Rate:
        return Rate(currency, on, Decimal(TABLE[currency][on.isoformat()]))


with tempfile.TemporaryDirectory() as tmp:
    con = connect(Path(tmp) / "night.db")
    load_datasets(con, HERE.parents[1] / "datasets")
    report, held = run_import(
        feed, con, load_policies(HERE / "policies"), PublishedRates()
    )
    for line in report:
        ref, _, outcome = line.partition("  ")
        row = {"ref": ref, "outcome": outcome}
        # "saved X-1207: 480.00 EUR = 514.32 USD, approval ..."
        if outcome.startswith("saved"):
            x = get_expense(con, outcome.split()[1].rstrip(":"))
            usd = outcome.split(" = ")[1].split()[0]
            row |= {"total": str(x.total_paid), "currency": x.currency, "usd": usd,
                    "approval": "REQUIRED" in outcome}  # fmt: skip
        print(json.dumps(row))
