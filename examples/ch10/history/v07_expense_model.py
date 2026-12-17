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
    version: str
    approval_limit: Decimal = Decimal("500.00")
    receipt_limit: Decimal = Decimal("75.00")

    def requires_approval(self, expense: Expense) -> bool:
        # 7.2: inclusive (A1), total paid (A3)
        return expense.total_paid >= self.approval_limit

    def requires_receipt(self, expense: Expense) -> bool:
        return expense.total_paid > self.receipt_limit  # 7.3: exclusive (A4)
