"""Exercise: predict the output before running this file."""

from decimal import Decimal

from expense_rules import meal_within_limit, requires_receipt

amounts = [Decimal("60.00"), Decimal("60.01"), Decimal("75.00"), Decimal("75.01")]
for amount in amounts:
    print(amount, meal_within_limit(amount), requires_receipt(amount))
