"""Use the v0.4 model for one week (fictional data)."""

from datetime import date, datetime
from decimal import Decimal

from expense_model import Employee, Expense, ExpensePolicy, open_request

policy = ExpensePolicy(version="EP-7 rev. 2027-03-22")
jun = Employee("E-114", "Jun Park", "employee", manager_id="E-103", region="West")
hotel = Expense(
    "X-0301",
    "E-114",
    date(2027, 3, 29),
    "lodging",
    Decimal("462.00"),
    tax=Decimal("38.00"),
    receipt_attached=True,
)
taxi = Expense(
    "X-0302", "E-114", date(2027, 3, 29), "ground_transport", Decimal("41.25")
)

for line in (hotel, taxi):
    print(
        f"{line.expense_id} total {line.total_paid}: approval "
        f"{policy.requires_approval(line)}, "
        f"receipt {policy.requires_receipt(line)}"
    )

request = open_request(hotel, jun, policy, "R-0001")
print(
    "Request:",
    request.request_id,
    "to",
    request.approver_id,
    "under",
    request.policy_version,
)
request.approve(by="E-103", at=datetime(2027, 3, 30, 9, 15))
print("Status:", request.status, "|", request.history[0])
try:
    request.reject(by="E-103", at=datetime(2027, 3, 30, 9, 20), note="changed my mind")
except ValueError as error:
    print("Refused:", error)
