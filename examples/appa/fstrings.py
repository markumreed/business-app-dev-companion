"""Formatting values in text with f-strings (Appendix A; fictional data)."""

from decimal import Decimal

line_id, amount, approval = "X-0104", Decimal("1512.4"), True

print(f"{line_id} costs {amount}")  # the value as str() shows it
print(f"{line_id} costs ${amount:,.2f}")  # thousands separator, two places
print(f"[{line_id:<8}] [{amount:>9}] [{'YES' if approval else 'no':^5}]")
print(f"{amount + Decimal('40.00')=}")  # the expression, then its value
print(f"{Decimal('0.005'):.2f} {Decimal('0.015'):.2f}")  # display rounds half to even
