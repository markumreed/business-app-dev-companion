"""Expense lines for Chapter 8's demonstrations (Kestrel Ridge, fictional)."""

from datetime import date
from decimal import Decimal

from expense_model import Expense

# Planted in datasets/expenses.csv: 462.13 + 37.87 tax = exactly 500.00.
HOTEL = Expense(
    "X-1042",
    "E-117",
    date(2027, 3, 12),
    "lodging",
    Decimal("462.13"),
    tax=Decimal("37.87"),
    description="Hotel, customer visits",
    receipt_attached=True,
    submitted_date=date(2027, 3, 28),
)

# Jun's dinner, submitted on April 6: the next line after the dataset.
JUN_DINNER = Expense(
    "X-1201",
    "E-114",
    date(2027, 4, 5),
    "meals",
    Decimal("41.60"),
    tax=Decimal("3.33"),
    tip=Decimal("8.32"),
    description="Dinner while traveling",
    submitted_date=date(2027, 4, 6),
)
