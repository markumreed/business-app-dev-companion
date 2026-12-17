"""Prediction item 13 (Appendix A): float and Decimal."""

from decimal import ROUND_HALF_UP, Decimal

print(0.1 * 3 == 0.3, Decimal("0.1") * 3 == Decimal("0.3"))
print(round(2.675, 2), Decimal("2.675").quantize(Decimal("0.01"), ROUND_HALF_UP))
