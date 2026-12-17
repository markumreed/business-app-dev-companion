from decimal import Decimal

import pytest
from expense_model import ExpensePolicy
from overbuilt_policy import ApprovalRuleFactory, PolicyContext
from policy_record import policy_from_record
from revision_demo import CURRENT, line


def test_the_current_record_gives_the_v04_defaults():
    assert policy_from_record(CURRENT) == ExpensePolicy(version="EP-7 rev. 2027-03-22")


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"version": " "}, "version"),
        ({"approval_limit": 500}, "approval_limit"),
        ({"receipt_limit": "seventy-five"}, "receipt_limit"),
        ({"meal_limit_per_person": "0"}, "meal_limit_per_person"),
        ({"approval_limit": "NaN"}, "approval_limit"),
        ({"submission_window_days": "60"}, "submission_window_days"),
        ({"submission_window_days": True}, "submission_window_days"),
    ],
)
def test_unusable_records_are_refused_by_field(change, field):
    with pytest.raises(ValueError, match=field):
        policy_from_record(CURRENT | change)


def test_the_overbuilt_design_decides_the_same_as_a_record():
    record_policy = policy_from_record(CURRENT)
    factory_policy = PolicyContext(
        ApprovalRuleFactory.create("inclusive", Decimal("500.00"))
    )
    assert factory_policy.requires_approval(line) == record_policy.requires_approval(
        line
    )


def test_choosing_the_wrong_class_silently_changes_a_decided_reading():
    exactly = line.__class__(
        **{**line.__dict__, "amount": Decimal("500.00"), "tax": Decimal("0")}
    )
    wrong = PolicyContext(ApprovalRuleFactory.create("exclusive", Decimal("500.00")))
    assert policy_from_record(CURRENT).requires_approval(exactly) is True
    assert wrong.requires_approval(exactly) is False
