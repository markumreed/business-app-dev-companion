"""BEFORE: the audit report's copy of the rule."""

from decimal import Decimal

LIMIT = Decimal("500.00")


def audit_flags(total: Decimal) -> bool:
    return total >= LIMIT
