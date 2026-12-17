"""BEFORE: the approval step's copy of the rule."""

from decimal import Decimal


def route_to_manager(total: Decimal) -> bool:
    return total >= Decimal("500.00")  # updated after Renée's decision in Chapter 5
