"""v1.4: a preview makes the same decision a submission makes, and stores nothing."""

from datetime import date
from decimal import Decimal

import pytest
from expense_app.preview import preview_expense
from expense_app.services import Rejected, submit_expense
from plan import PLAN, outcome

TABLES = ("expenses", "approval_requests", "conversions", "audit_log")


def stored(con) -> dict[str, int]:
    return {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLES}


def preview_outcome(preview) -> str:
    """The preview's decision in the plan's words."""
    approval = (
        f"approval {preview.approver.employee_id}"
        if preview.approver
        else "no approval"
    )
    receipt = "receipt" if preview.receipt_required else "no receipt"
    return f"{preview.total_usd} USD; {approval}; {receipt}"


@pytest.mark.parametrize("case", PLAN, ids=[case.case_id for case in PLAN])
def test_preview_agrees_with_the_plan_and_with_submission(
    con, policy, published_rates, case
):
    line = (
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
    before = stored(con)
    try:
        previewed = preview_outcome(preview_expense(*line))
    except Rejected as refusal:
        previewed = f"refused: {refusal}"
    assert stored(con) == before  # a preview stores nothing
    try:
        submitted = outcome(submit_expense(*line))
    except Rejected as refusal:
        submitted = f"refused: {refusal}"
    assert previewed == submitted == case.expected


def test_the_preview_says_what_it_does_not_check(con, policy, published_rates):
    preview = preview_expense(
        con,
        policy,
        published_rates,
        "E-117",
        date(2027, 5, 21),
        "meals",
        Decimal("41.00"),
        tip=Decimal("7.20"),
    )
    assert any("7.4 and 7.5" in note for note in preview.not_checked)
    assert any("7.6" in note for note in preview.not_checked)
