"""Kestrel Ridge Outfitters (fictional): the rules used by the screening report."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Expense:
    expense_id: str
    amount: Decimal
    tax: Decimal = Decimal("0.00")
    tip: Decimal = Decimal("0.00")

    @property
    def total_paid(self) -> Decimal:
        return self.amount + self.tax + self.tip


@dataclass(frozen=True)
class ExpensePolicy:
    """EP-7 limits, in U.S. dollars."""

    version: str
    approval_limit: Decimal = Decimal("500.00")
    receipt_limit: Decimal = Decimal("75.00")

    def requires_approval(self, expense: Expense) -> bool:
        """Rule 7.2: lines at or above the approval limit need a manager's approval."""
        return _at_or_above(expense.amount, self.approval_limit)

    def requires_receipt(self, expense: Expense) -> bool:
        """Rule 7.3: lines above the receipt limit need a receipt."""
        return _above(expense.total_paid, self.receipt_limit)


def _at_or_above(value: Decimal, limit: Decimal) -> bool:
    return value >= limit


def _above(value: Decimal, limit: Decimal) -> bool:
    return value > limit
