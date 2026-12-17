"""Kestrel Ridge Outfitters (fictional): EP-7 rules 7.2-7.6 as
functions (application v0.2).

Each function answers one business question. The comment on each "consequential line"
says which policy words the line encodes. Two readings are still open and marked OPEN.
"""

from datetime import date
from decimal import Decimal

APPROVAL_LIMIT = Decimal("500.00")  # EP-7.2
RECEIPT_LIMIT = Decimal("75.00")  # EP-7.3
MEAL_DAILY_LIMIT = Decimal("60.00")  # EP-7.4, per person per day
SUBMISSION_WINDOW_DAYS = 60  # EP-7.6


def requires_approval(amount: Decimal) -> bool:
    """EP-7.2: 'Expenses over $500 require manager approval.'"""
    # consequential: "over" read as >. OPEN: is $500.00 over?
    return amount > APPROVAL_LIMIT


def requires_receipt(amount: Decimal) -> bool:
    """EP-7.3: 'Receipts are required for any expense over $75.'"""
    return amount > RECEIPT_LIMIT  # consequential: "over" read as >


def meal_within_limit(meal_total_for_day: Decimal) -> bool:
    """EP-7.4: meals 'reimbursed up to $60 per person per day' (one person)."""
    return meal_total_for_day <= MEAL_DAILY_LIMIT  # consequential: "up to" read as <=


def alcohol_reimbursable(client_entertainment: bool, approved_in_advance: bool) -> bool:
    """EP-7.5: alcohol only for client entertainment approved in advance."""
    # consequential: both must be true
    return client_entertainment and approved_in_advance


def submitted_in_time(expense_date: date, submitted: date) -> bool:
    """EP-7.6: 'Claims must be submitted within 60 days of the expense date.'"""
    days_elapsed = (submitted - expense_date).days
    # consequential. OPEN: does day 60 count?
    return days_elapsed <= SUBMISSION_WINDOW_DAYS


def weekly_summary(expenses: list[dict]) -> dict:
    """Total a week of expense lines and list which lines need approval or a receipt."""
    total = Decimal("0.00")
    needs_approval = []
    needs_receipt = []
    for line in expenses:
        total = total + line["amount"]
        if requires_approval(line["amount"]):
            needs_approval.append(line["id"])
        if requires_receipt(line["amount"]):
            needs_receipt.append(line["id"])
    return {
        "total": total,
        "needs_approval": needs_approval,
        "needs_receipt": needs_receipt,
    }
