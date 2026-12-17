"""Two policy revisions, one program. The second is a test revision, not a decision."""

from datetime import date
from decimal import Decimal

from expense_model import Expense
from policy_record import policy_from_record

CURRENT = {
    "version": "EP-7 rev. 2027-03-22",
    "approval_limit": "500.00",
    "receipt_limit": "75.00",
    "meal_limit_per_person": "60.00",
    "submission_window_days": 60,
}
TEST_REVISION = CURRENT | {"version": "test revision T-1", "approval_limit": "400.00"}
BAD_RECORD = CURRENT | {"version": "test revision T-2", "approval_limit": 400.0}

line = Expense(
    "X-0705",
    "E-114",
    date(2027, 4, 9),
    "lodging",
    Decimal("410.00"),
    tax=Decimal("32.80"),
)
if __name__ == "__main__":
    for record in (CURRENT, TEST_REVISION):
        policy = policy_from_record(record)
        needed = policy.requires_approval(line)
        print(f"{policy.version}: approval needed for {line.total_paid}? {needed}")
    try:
        policy_from_record(BAD_RECORD)
    except ValueError as error:
        print("Refused:", error)
