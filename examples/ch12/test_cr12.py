"""CR-12 acceptance tests: outcomes predicted before the change, at every new edge."""

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from ai_cr12_change import assistant_schedule
from expense_app.policy_source import PolicyUnavailable, load_policies
from expense_app.services import Rejected, submit_expense
from scenarios import SCENARIOS

HERE = Path(__file__).parent


def outcome(con, policies, who: str, category: str, amount: str, day: date) -> str:
    try:
        result = submit_expense(
            con, policies, None, who, day, category, Decimal(amount)
        )
    except Rejected:
        return "refused"
    return f"approval {result.request.approver_id}" if result.request else "no approval"


@pytest.mark.parametrize(
    ("who", "category", "amount", "day", "expected"),
    [scenario[1:] for scenario in SCENARIOS],
    ids=[" ".join(scenario[0].split()) for scenario in SCENARIOS],
)
def test_cr12_scenario(con, policy, who, category, amount, day, expected) -> None:
    assert outcome(con, policy, who, category, amount, day) == expected


def test_the_cr12_revision_takes_effect_on_july_1(policy) -> None:
    assert policy.in_effect_on(date(2027, 6, 30)).version == "EP-7 rev. 2027-03-22"
    assert policy.in_effect_on(date(2027, 7, 1)).version == "EP-7 rev. 2027-04-30"


def test_receipt_rule_is_unchanged(policy) -> None:  # CR-12(c)
    old, new = (
        policy.in_effect_on(date(2027, 6, 30)),
        policy.in_effect_on(date(2027, 7, 1)),
    )
    for total in (Decimal("75.00"), Decimal("75.01")):
        assert new.requires_receipt(total) == old.requires_receipt(total)


def test_a_line_before_any_revision_is_refused_not_guessed(con, policy) -> None:
    with pytest.raises(
        Rejected, match="no revision of EP-7 is in effect on 2026-12-31"
    ):
        submit_expense(
            con, policy, None, "E-117", date(2026, 12, 31), "meals", Decimal("9.00")
        )


def test_two_revisions_may_not_start_on_the_same_day(tmp_path) -> None:
    text = (HERE / "policies" / "ep7-rev-2027-03-22.json").read_text(encoding="utf-8")
    for name in ("a.json", "b.json"):
        (tmp_path / name).write_text(text, encoding="utf-8")
    with pytest.raises(PolicyUnavailable, match="same day"):
        load_policies(tmp_path)


def test_the_assistants_change_fails_these_tests(con) -> None:
    failing = [
        " ".join(label.split())
        for label, who, category, amount, day, expected in SCENARIOS
        if outcome(con, assistant_schedule(), who, category, amount, day) != expected
    ]
    assert failing == [
        "Employee $500.00 lodging Jul 6",
        "Director $750.00 lodging Jul 6",
        "Employee $40.00 client lunch Jun 30",
        "Director $600.00 lodging Jun 30",
    ]
