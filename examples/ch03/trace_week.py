"""Print a trace table of weekly_summary's loop: the values after each pass."""

from decimal import Decimal

from expense_rules import requires_approval, requires_receipt
from sample_week import JUN_WEEK

total = Decimal("0.00")
print(
    f"{'pass':<5}{'line':<8}{'amount':>8}  {'approval?':<10}{'receipt?':<9}{'total':>8}"
)
for number, line in enumerate(JUN_WEEK, start=1):
    total = total + line["amount"]
    approval = requires_approval(line["amount"])
    receipt = requires_receipt(line["amount"])
    print(
        f"{number:<5}{line['id']:<8}{line['amount']:>8}  "
        f"{approval!s:<10}{receipt!s:<9}{total:>8}"
    )
