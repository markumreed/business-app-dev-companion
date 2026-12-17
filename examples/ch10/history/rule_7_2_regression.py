"""Rule 7.2 applies to the total paid, including tax and tip (A3, decided March 17)."""

from decimal import Decimal

from expense_model import Expense, ExpensePolicy

POLICY = ExpensePolicy(version="test")


def test_tax_can_bring_a_line_to_the_approval_limit() -> None:
    hotel = Expense("X-1042", Decimal("462.13"), tax=Decimal("37.87"))
    assert POLICY.requires_approval(hotel)


def test_tip_counts_toward_the_approval_limit() -> None:
    dinner = Expense(
        "X-1203", Decimal("420.00"), tax=Decimal("33.60"), tip=Decimal("75.60")
    )
    assert POLICY.requires_approval(dinner)
