"""Comprehensions: a loop that builds a collection (Appendix A; fictional data)."""

from decimal import Decimal

amounts = {"X-0101": Decimal("189.00"), "X-0102": Decimal("58.00"),
           "X-0103": Decimal("500.00"), "X-0104": Decimal("512.40")}  # fmt: skip

needs_receipt = []  # the loop the comprehension below replaces
for line_id, amount in amounts.items():
    if amount > 75:
        needs_receipt.append(line_id)
print(needs_receipt)

print([line_id for line_id, amount in amounts.items() if amount > 75])
print({line_id: amount >= 500 for line_id, amount in amounts.items()})
print(sum(amount for amount in amounts.values() if amount >= 500))
