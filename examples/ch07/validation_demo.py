"""Validation on creation (Chapter 7): an invalid expense line cannot be made."""

from datetime import date
from decimal import Decimal

from expense_model import Expense

GOOD = {
    "expense_id": "X-0704",
    "employee_id": "E-114",
    "expense_date": date(2027, 4, 8),
    "category": "lodging",
    "amount": Decimal("140.00"),
}

ATTEMPTS = [
    ("category='lodgng'", {"category": "lodgng"}),
    ("tip=Decimal('-5.00')", {"tip": Decimal("-5.00")}),
    ("attendees=0", {"attendees": 0}),
    ("(nothing wrong)", {}),
]

for label, change in ATTEMPTS:
    try:
        line = Expense(**(GOOD | change))
        print(f"{label:22} -> created {line.expense_id}, total paid {line.total_paid}")
    except ValueError as error:
        print(f"{label:22} -> ValueError: {error}")
