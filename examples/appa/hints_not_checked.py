"""Type hints are not checked when the program runs (Appendix A)."""

from decimal import Decimal


def requires_receipt(amount: Decimal) -> bool:
    return amount > 75


print(requires_receipt(Decimal("75.01")))
print(requires_receipt(75.01))
try:
    print(requires_receipt("75.01"))
except TypeError as error:
    print("TypeError:", error)
