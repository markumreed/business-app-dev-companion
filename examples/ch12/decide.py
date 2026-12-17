"""Decide lines with one version of the application, through its own service layer.

    python decide.py ../ch11 scenarios      the CR-12 scenarios under v1.0
    python decide.py . dataset              every dataset line under v1.1
    python decide.py . dataset --cr12-all   as if CR-12 had applied from January 1

Prints one result per line, so two versions' results can be compared.
"""

import dataclasses
import json
import sys
import tempfile
from datetime import date
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERSION = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(VERSION))  # import that version's expense_app, not this folder's

from expense_app import policy_source  # noqa: E402
from expense_app.csv_io import parse_employee, parse_expense, read_rows  # noqa: E402
from expense_app.domain import Rate  # noqa: E402
from expense_app.services import Rejected, submit_expense  # noqa: E402
from expense_app.storage import add_employee, connect  # noqa: E402
from scenarios import SCENARIOS  # noqa: E402

DATASETS = HERE.parents[1] / "datasets"
RATES = json.loads((HERE / "bank_rates.json").read_text(encoding="utf-8"))


class PublishedRates:  # the fictional bank's published rates, without the network
    def rate_for(self, currency: str, on: date) -> Rate:
        return Rate(currency, on, Decimal(RATES[currency][on.isoformat()]))


def policy_for_this_version():
    if not hasattr(policy_source, "load_policies"):
        # v1.0: one policy file
        return policy_source.load_policy(VERSION / "policy.json")
    if "--cr12-all" in sys.argv:  # what if: the CR-12 revision in force all along
        cr12 = policy_source.load_policy(
            VERSION / "policies" / "ep7-rev-2027-04-30.json"
        )
        return policy_source.PolicySchedule(
            (dataclasses.replace(cr12, effective=date.min),)
        )
    return policy_source.load_policies(VERSION / "policies")  # v1.1: every revision


def decide(
    con, policy, employee: str, day: date, category: str, amount: Decimal, **rest
) -> str:
    try:
        result = submit_expense(
            con, policy, PublishedRates(), employee, day, category, amount, **rest
        )
    except Rejected as error:
        return f"refused: {error}"
    except Exception as error:  # characterizing: record every outcome, crashes included
        return f"{type(error).__name__}: {error}"
    return f"approval {result.request.approver_id}" if result.request else "no approval"


policy = policy_for_this_version()
with tempfile.TemporaryDirectory() as tmp:
    con = connect(Path(tmp) / "decisions.db")
    with con:
        for row in read_rows(DATASETS / "employees.csv"):
            add_employee(con, parse_employee(row))
    if sys.argv[2] == "scenarios":
        for _, who, category, amount, day, _ in SCENARIOS:
            print(decide(con, policy, who, day, category, Decimal(amount)))
    else:
        for row in read_rows(DATASETS / "expenses.csv"):
            x = parse_expense(row)
            outcome = decide(
                con,
                policy,
                x.employee_id,
                x.expense_date,
                x.category,
                x.amount,
                tax=x.tax,
                tip=x.tip,
                currency=x.currency,
                attendees=x.attendees,
            )
            print(f"{x.expense_id},{x.category},{outcome}")
