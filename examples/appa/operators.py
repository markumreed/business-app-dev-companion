"""Arithmetic, comparison, and Boolean operators (Appendix A)."""

from decimal import Decimal

print(7 / 2, 7 // 2, 7 % 2, 2**3)
print(-1**2, (-1) ** 2, 2 + 3 * 4, (2 + 3) * 4)  # fmt: skip
print(divmod(17, 7))  # 17 days: whole weeks and days left over

amount = Decimal("75.00")
print(amount > 75, amount >= 75, Decimal("0") < amount <= Decimal("500"))
print("lodging" == "Lodging", "lodging" in ["lodging", "meals"])

for value in [0, "", "meals"]:
    print(repr(value), repr(value or "none"), repr(value and "receipt"))
print(not [], not [0])
