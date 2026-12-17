"""Elena Vargas's independent cases (May 6), written from EP-7 without reading
the code (fictional).

Each case is run through the service layer. Where Elena expects a flag, v1.2
has no such outcome.
"""

import json
import tempfile
from datetime import date
from decimal import Decimal
from pathlib import Path

from expense_app.csv_io import read_rows
from expense_app.domain import Rate
from expense_app.policy_source import load_policies
from expense_app.services import Rejected, submit_expense
from expense_app.storage import connect, load_datasets
from plan import outcome

HERE = Path(__file__).parent
RATES = json.loads((HERE / "bank_rates.json").read_text(encoding="utf-8"))


class PublishedRates:
    def rate_for(self, currency: str, on: date) -> Rate:
        return Rate(currency, on, Decimal(RATES[currency][on.isoformat()]))


policies = load_policies(HERE / "policies")
with tempfile.TemporaryDirectory() as tmp:
    con = connect(Path(tmp) / "elena.db")
    load_datasets(con, HERE.parents[1] / "datasets")
    print(f"{'Case':<6}{'Rule':<5}{'Outcome':<52}Verdict")
    for case in read_rows(HERE / "elena_cases.csv"):
        try:
            observed = outcome(
                submit_expense(
                    con, policies, PublishedRates(), case["employee"],
                    date.fromisoformat(case["expense_date"]), case["category"],
                    Decimal(case["amount"]), Decimal(case["tax"]), Decimal(case["tip"]),
                    case["currency"], case["note"], attendees=int(case["attendees"]),
                    submitted=date.fromisoformat(case["submitted"]),
                )
            )  # fmt: skip
        except Rejected as refusal:
            observed = f"refused: {refusal}"
        expected = case["elena_expects"]
        if expected.startswith("flag:"):
            verdict = "no such outcome"
        else:
            verdict = "agrees" if observed == expected else "DISAGREES"
        said, gives = (
            text.replace(" on record for E-102", "") for text in (expected, observed)
        )
        print(f"{case['case']:<6}{case['rule']:<5}Elena expects  {said}")
        print(f"{'':<11}v1.2 gives     {gives:<37}{verdict}")
