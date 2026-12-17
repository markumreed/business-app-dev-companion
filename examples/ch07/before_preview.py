"""BEFORE (v0.3 as it grew): the submission preview's copy of the approval rule."""

from decimal import Decimal


def preview_needs_approval(total: Decimal) -> bool:
    return total > 500  # copied from the original policy text in Chapter 3
