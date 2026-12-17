"""A flawed business rule and its correction (Appendix A; Kestrel Ridge Outfitters is
fictional). EP-7.2 as Renée decided it (A1): $500.00 or more needs manager approval.
EP-7.3 (A4): a receipt is required for any expense over $75.00. A line can need both."""

from decimal import Decimal


def checks_flawed(amount: Decimal) -> list[str]:
    checks = []
    if amount > 75:
        checks.append("receipt")
    elif amount >= 500:
        checks.append("approval")
    return checks


def checks(amount: Decimal) -> list[str]:
    needed = []
    if amount > 75:
        needed.append("receipt")
    if amount >= 500:
        needed.append("approval")
    return needed


if __name__ == "__main__":
    for amount in [Decimal("58.00"), Decimal("189.00"), Decimal("500.00")]:
        print(amount, checks_flawed(amount), checks(amount))
