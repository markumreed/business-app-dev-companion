"""An AI assistant's refactor of the submission screen (see Chapter 7). Not in v0.4."""

from decimal import Decimal

from expense_model import Expense


def approval_badge(expense: Expense) -> str:
    if expense.total_paid >= Decimal("500.00"):
        return "Needs manager approval"
    return ""
