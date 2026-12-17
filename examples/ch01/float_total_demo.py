"""One hotel bill, three charges that total exactly $500.00 (fictional).

The app adds each charge to a running total as the employee enters it.
"""

from decimal import Decimal

from prototype import needs_approval

charges = ["100.07", "157.98", "241.95"]

float_total = 0.0
decimal_total = Decimal("0.00")
for charge in charges:
    float_total += float(charge)
    decimal_total += Decimal(charge)

print(f"float total:   {float_total!r}")
print(f"Decimal total: {decimal_total}")
print(f"prototype (float):    needs approval = {needs_approval(float_total)}")
print(f"same rule (Decimal):  needs approval = {decimal_total >= Decimal('500.00')}")
