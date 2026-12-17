"""Screening report: lines needing approval and a receipt (Kestrel Ridge, fictional)."""

import csv
import subprocess
import sys
from decimal import Decimal

from expense_model import Expense, ExpensePolicy

policy = ExpensePolicy(version="EP-7 rev. 2027-03-22")
code = subprocess.run(
    ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True
).stdout.strip()
print(f"Screening report ({policy.version}; code {code}) for {sys.argv[1]}")
with open(sys.argv[1], newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        line = Expense(
            row["expense_id"],
            Decimal(row["amount"]),
            Decimal(row["tax"]),
            Decimal(row["tip"]),
        )
        approval = "YES" if policy.requires_approval(line) else "no"
        receipt = "yes" if policy.requires_receipt(line) else "no"
        print(
            f"  {line.expense_id}  {line.total_paid:>7}  approval "
            f"{approval:<3}  receipt {receipt}"
        )
