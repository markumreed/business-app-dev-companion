"""Prediction item 4 (Appendix A). EP-7.3: "Receipts are required for any expense
over $75." Does the function say what the rule says?"""

from decimal import Decimal


def requires_receipt(amount: Decimal) -> bool:
    return amount >= Decimal("75.00")


for amount in ["74.99", "75.00", "75.01"]:
    print(amount, requires_receipt(Decimal(amount)))
