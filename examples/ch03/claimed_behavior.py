"""Test an AI explanation against the code: does the loop check the
week's TOTAL against $500?

The explanation claimed: "weekly_summary flags the week for approval when the week's
total is over $500." Three ordinary lines whose total is over $500 distinguish that
claim from the real behavior.
"""

from decimal import Decimal

from expense_rules import weekly_summary

week = [
    {"id": "X-0201", "amount": Decimal("210.00")},
    {"id": "X-0202", "amount": Decimal("185.00")},
    {"id": "X-0203", "amount": Decimal("160.00")},
]
summary = weekly_summary(week)
print("Week total:          ", summary["total"])
print("Claim predicts:       approval needed (total over $500)")
print("Code actually flags: ", summary["needs_approval"] or "nothing")
