"""Kestrel Ridge Outfitters (fictional): expense approval rule, version 0.1.

Policy EP-7.2 says: "Expenses over $500 require manager approval before reimbursement."
The two functions below are two readings of that sentence. Only the policy owner can say
which reading is correct; this file exists to show exactly where the readings disagree.
"""

from decimal import Decimal

APPROVAL_LIMIT = Decimal("500.00")


def requires_approval_over_limit(amount: Decimal) -> bool:
    """Reading A: "over $500" means strictly more than $500.00."""
    return amount > APPROVAL_LIMIT


def requires_approval_at_or_over_limit(amount: Decimal) -> bool:
    """Reading B: "$500 and up" means $500.00 or more."""
    return amount >= APPROVAL_LIMIT


if __name__ == "__main__":
    print(f"{'Amount':>8}  {'Reading A (>)':>13}  {'Reading B (>=)':>14}")
    for text in ("499.99", "500.00", "500.01"):
        amount = Decimal(text)
        reading_a = requires_approval_over_limit(amount)
        reading_b = requires_approval_at_or_over_limit(amount)
        print(f"{amount:>8}  {reading_a!s:>13}  {reading_b!s:>14}")
