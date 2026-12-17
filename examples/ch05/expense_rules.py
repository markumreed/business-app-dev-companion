"""Kestrel Ridge Outfitters (fictional): EP-7 rules, application v0.3 (Chapter 5).

Changed from v0.2 after the interviews, by decision of the policy owner
(rule record BR-7.2):
  A1  a line of exactly $500.00 requires approval      -> >=
  A2  the limit applies to each expense line           -> one call per line
  A3  the amount is the total paid, with tax and tip   -> line_total()
"""

from datetime import date
from decimal import Decimal

APPROVAL_LIMIT = Decimal("500.00")  # EP-7.2 (reworded: "$500.00 or more")
RECEIPT_LIMIT = Decimal("75.00")  # EP-7.3
MEAL_DAILY_LIMIT = Decimal("60.00")  # EP-7.4
SUBMISSION_WINDOW_DAYS = 60  # EP-7.6


def line_total(
    amount: Decimal, tax: Decimal = Decimal("0.00"), tip: Decimal = Decimal("0.00")
):
    """A3: the amount a rule is applied to is everything paid for the line."""
    return amount + tax + tip


def requires_approval(total_paid: Decimal) -> bool:
    """EP-7.2 as decided (BR-7.2): a line of $500.00 or more needs manager approval."""
    return total_paid >= APPROVAL_LIMIT  # consequential: A1 decided, inclusive


def requires_receipt(amount: Decimal) -> bool:
    """EP-7.3: 'Receipts are required for any expense over $75.'"""
    return amount > RECEIPT_LIMIT  # consequential: written reading


def meal_within_limit(meal_total_for_day: Decimal) -> bool:
    """EP-7.4, one person. OPEN: shared meals (A7)."""
    return meal_total_for_day <= MEAL_DAILY_LIMIT


def alcohol_reimbursable(client_entertainment: bool, approved_in_advance: bool) -> bool:
    """EP-7.5."""
    return client_entertainment and approved_in_advance


def submitted_in_time(expense_date: date, submitted: date) -> bool:
    """EP-7.6. OPEN: does day 60 count? (A5)"""
    return (submitted - expense_date).days <= SUBMISSION_WINDOW_DAYS
