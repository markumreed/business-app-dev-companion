"""A class written by hand: constructor, attributes, a method, and a representation
(Appendix B; Kestrel Ridge Outfitters is fictional)."""

from decimal import Decimal

ZERO = Decimal("0.00")


class ExpenseLine:
    """One line of an expense claim."""

    def __init__(
        self, line_id: str, category: str, amount: Decimal, tax=ZERO, tip=ZERO
    ) -> None:
        if min(amount, tax, tip) < ZERO:
            raise ValueError(f"{line_id}: amounts cannot be negative")
        self.line_id = line_id
        self.category = category
        self.amount = amount
        self.tax = tax
        self.tip = tip

    def total_paid(self) -> Decimal:
        """A3: the rules apply to everything paid for the line."""
        return self.amount + self.tax + self.tip

    def __repr__(self) -> str:
        return f"ExpenseLine({self.line_id!r}, {self.category!r}, {self.amount})"


if __name__ == "__main__":
    dinner = ExpenseLine("X-0102", "meals", Decimal("48.00"), tip=Decimal("10.00"))
    hotel = ExpenseLine("X-0101", "lodging", Decimal("189.00"))
    print(dinner, dinner.total_paid())
    print(hotel, hotel.total_paid(), type(hotel).__name__)

    copy = ExpenseLine("X-0101", "lodging", Decimal("189.00"))
    print(hotel == copy, hotel is copy)
    try:
        ExpenseLine("X-0109", "meals", Decimal("-5.00"))
    except ValueError as error:
        print("ValueError:", error)
