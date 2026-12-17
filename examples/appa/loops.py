"""for and while loops (Appendix A; fictional data)."""

from decimal import Decimal

amounts = [Decimal("189.00"), Decimal("58.00"), Decimal("500.00"), Decimal("512.40")]

total = Decimal("0.00")
for amount in amounts:
    total += amount
print("total", total)

for number, amount in enumerate(amounts, start=1):
    if amount <= 75:
        continue
    print(number, amount)

ids = ["X-0101", "X-0102", "X-0103", "X-0104"]
for line_id, amount in zip(ids, amounts, strict=True):
    if amount > 200:
        print("first over $200:", line_id)
        break

budget = Decimal("700.00")
spent, count = Decimal("0.00"), 0
while count < len(amounts) and spent + amounts[count] <= budget:
    spent += amounts[count]
    count += 1
print(count, "lines fit in", budget, "spent", spent)
print(list(range(3)), list(range(1, 10, 4)))
