"""Typed text into money (Chapter 3): a careful version, and one that hides mistakes."""

from collections.abc import Iterator
from decimal import Decimal, InvalidOperation


def parse_amount(text: str) -> Decimal:
    """The amount in text such as '48.20'; a ValueError says what to fix."""
    try:
        amount = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"amount must be a number like 42.50, not {text!r}") from None
    if not amount.is_finite() or amount <= 0:
        raise ValueError(f"amount must be a number more than zero, not {text!r}")
    return amount


def parse_amount_silently(text: str) -> Decimal:
    """DON'T: any problem becomes 0.00, and the program carries on regardless."""
    try:
        return Decimal(text)
    except Exception:
        return Decimal("0.00")


def ask_for_amount(answers: Iterator[str], attempts: int = 3) -> Decimal | None:
    """Ask until a valid amount is typed, at most `attempts` times; None if never."""
    tries = 0
    while tries < attempts:
        text = next(answers)
        tries = tries + 1
        try:
            return parse_amount(text)
        except ValueError as error:
            print(f"  Try again: {error}")
    return None
