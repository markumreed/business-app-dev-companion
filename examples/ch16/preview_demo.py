"""What v1.4's preview says about three lines before anything is sent (fictional)."""

from datetime import date
from decimal import Decimal

from expense_app.preview import preview_expense
from session_copy import session_copy

LINES = [  # employee, date, category, amount before tax and tip, tax, tip, currency
    ("E-117", date(2027, 5, 7), "lodging", "609.73", "79.27", "0.00", "CAD"),
    (
        "E-114",
        date(2027, 5, 27),
        "client_entertainment",
        "455.00",
        "0.00",
        "75.00",
        "USD",
    ),
    ("E-114", date(2027, 7, 6), "client_entertainment", "41.00", "0.00", "7.20", "USD"),
]

with session_copy() as (con, policies, rates):
    for who, day, category, amount, tax, tip, currency in LINES:
        money = (Decimal(amount), Decimal(tax), Decimal(tip))
        p = preview_expense(con, policies, rates, who, day, category, *money, currency)
        approval = f"needed from {p.approver.name}" if p.approver else "not needed"
        print(f"{who} {day} {category}: {p.total_usd} USD, approval {approval}")
        for line in p.reasons:
            print(f"    {line}")
    print("Every preview also lists what it does not check:")
    for line in p.not_checked:
        print(f"    {line}")
