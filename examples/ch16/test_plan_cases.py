"""Every case in the test plan, run through the service layer (the app's public API)."""

from decimal import Decimal

import pytest
from expense_app.services import Rejected, submit_expense
from plan import PLAN, outcome


@pytest.mark.parametrize("case", PLAN, ids=[case.case_id for case in PLAN])
def test_plan_case(con, policy, published_rates, case) -> None:
    try:
        observed = outcome(
            submit_expense(
                con,
                policy,
                published_rates,
                case.who,
                case.day,
                case.category,
                Decimal(case.amount),
                Decimal(case.tax),
                Decimal(case.tip),
                case.currency,
            )
        )
    except Rejected as refusal:
        observed = f"refused: {refusal}"
    assert observed == case.expected
