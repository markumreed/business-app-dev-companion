from datetime import date
from decimal import Decimal

import pytest
from expense_model import Expense, ExpensePolicy
from three_styles import WEEK, modular, object_oriented, procedural

POLICY = ExpensePolicy(version="test")


@pytest.mark.parametrize(
    "amount", ["0.01", "75.00", "75.01", "499.99", "500.00", "500.01"]
)
def test_all_three_styles_agree_at_every_boundary(amount):
    week = [Expense("X-1", "E-114", date(2027, 4, 5), "supplies", Decimal(amount))]
    assert procedural(week) == modular(week) == object_oriented(week, POLICY)


def test_the_sample_week():
    assert object_oriented(WEEK, POLICY) == [
        ("X-0701", ["receipt"]),
        ("X-0702", []),
        ("X-0703", ["approval", "receipt"]),
    ]


def test_only_the_object_version_follows_a_new_revision_without_a_code_change():
    revision = ExpensePolicy(version="test revision", approval_limit=Decimal("150.00"))
    assert object_oriented(WEEK, revision)[0] == ("X-0701", ["approval", "receipt"])
    assert procedural(WEEK)[0] == modular(WEEK)[0] == ("X-0701", ["receipt"])
