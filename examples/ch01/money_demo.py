"""Why the book stores money as Decimal: three receipts that should total $0.60."""

from decimal import Decimal

as_floats = 0.10 + 0.20 + 0.30
as_decimals = Decimal("0.10") + Decimal("0.20") + Decimal("0.30")

print(as_floats)
print(as_floats == 0.60)
print(as_decimals)
print(as_decimals == Decimal("0.60"))
