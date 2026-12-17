"""The same expense line as a frozen dataclass (Appendix B; fictional case)."""

from dataclasses import dataclass
from decimal import Decimal

ZERO = Decimal("0.00")


@dataclass(frozen=True)
class ExpenseLine:
    line_id: str
    category: str
    amount: Decimal
    tax: Decimal = ZERO
    tip: Decimal = ZERO

    def __post_init__(self) -> None:
        if min(self.amount, self.tax, self.tip) < ZERO:
            raise ValueError(f"{self.line_id}: amounts cannot be negative")

    @property
    def total_paid(self) -> Decimal:
        """A3: the rules apply to everything paid for the line."""
        return self.amount + self.tax + self.tip
