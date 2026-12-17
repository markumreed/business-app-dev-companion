"""Run the assistant's draft with a readable policy file and one cut off mid-copy."""

import tempfile
from datetime import date
from decimal import Decimal
from pathlib import Path

from ai_draft_approval import approval_step
from expense_model import Employee, Expense

HERE = Path(__file__).parent
jun = Employee("E-114", "Jun Park", "employee", manager_id="E-103", region="West")
flight = Expense("X-1201", "E-114", date(2027, 4, 12), "airfare", Decimal("900.00"))

with tempfile.TemporaryDirectory() as folder:
    cut_off = Path(folder) / "policy.json"
    cut_off.write_text(
        '{"version": "EP-7 rev. 2027-03-22", "approval_limit": ', encoding="utf-8"
    )
    for label, policy in (("readable", HERE / "policy.json"), ("cut off", cut_off)):
        request = approval_step(flight, jun, policy, "R-0001")
        outcome = (
            f"request {request.request_id} opened" if request else "NO approval request"
        )
        print(f"$900.00 flight, policy file {label + ':':<10} {outcome}")
