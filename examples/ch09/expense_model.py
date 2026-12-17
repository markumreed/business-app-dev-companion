"""Kestrel Ridge Outfitters (fictional): the domain model, application v0.6.

Each business rule has exactly one owner. ExpensePolicy owns every EP-7 limit
and boundary; other code asks the policy instead of keeping its own copy.
v0.5 added submitted_date.
"""

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

CATEGORIES = {
    "lodging",
    "meals",
    "airfare",
    "ground_transport",
    "supplies",
    "client_entertainment",
}
ROLES = {"employee", "manager", "regional_director", "ap_specialist", "auditor"}
ZERO = Decimal("0.00")


@dataclass(frozen=True)
class Employee:
    employee_id: str
    name: str
    role: str
    manager_id: str | None
    region: str

    def __post_init__(self) -> None:
        if self.role not in ROLES:
            raise ValueError(f"unknown role: {self.role}")


@dataclass(frozen=True)
class Expense:
    expense_id: str
    employee_id: str
    expense_date: date
    category: str
    amount: Decimal
    tax: Decimal = ZERO
    tip: Decimal = ZERO
    currency: str = "USD"
    description: str = ""
    receipt_attached: bool = False
    attendees: int = 1
    submitted_date: date | None = None

    def __post_init__(self) -> None:
        if self.category not in CATEGORIES:
            raise ValueError(f"unknown category: {self.category}")
        if min(self.amount, self.tax, self.tip) < ZERO:
            raise ValueError("amounts cannot be negative")
        if self.attendees < 1:
            raise ValueError("at least one attendee")
        if self.submitted_date is not None and self.submitted_date < self.expense_date:
            raise ValueError("submitted before the expense date")

    @property
    def total_paid(self) -> Decimal:
        """A3: rules apply to everything paid for the line."""
        return self.amount + self.tax + self.tip


@dataclass(frozen=True)
class ExpensePolicy:
    """EP-7 as decided by the Controller. The single source of truth for every limit."""

    version: str
    approval_limit: Decimal = Decimal("500.00")
    receipt_limit: Decimal = Decimal("75.00")
    meal_limit_per_person: Decimal = Decimal("60.00")
    submission_window_days: int = 60

    def requires_approval(self, expense: Expense) -> bool:
        return expense.total_paid >= self.approval_limit  # 7.2: inclusive (A1)

    def requires_receipt(self, expense: Expense) -> bool:
        return expense.total_paid > self.receipt_limit  # 7.3: exclusive (A4)

    def submitted_in_time(self, expense: Expense, submitted: date) -> bool:
        # A5
        return (submitted - expense.expense_date).days <= self.submission_window_days


@dataclass
class ApprovalRequest:
    """A manager's decision on one line. Its state changes only through its methods."""

    request_id: str
    expense_id: str
    approver_id: str
    policy_version: str
    status: str = "pending"
    decided_at: datetime | None = None
    note: str = ""
    history: list[str] = field(default_factory=list)

    def approve(self, by: str, at: datetime, note: str = "") -> None:
        self._decide("approved", by, at, note)

    def reject(self, by: str, at: datetime, note: str) -> None:
        if not note:
            raise ValueError("a rejection needs a reason")
        self._decide("rejected", by, at, note)

    def _decide(self, outcome: str, by: str, at: datetime, note: str) -> None:
        if self.status != "pending":
            raise ValueError(f"request {self.request_id} is already {self.status}")
        if by != self.approver_id:
            raise PermissionError(f"{by} is not the approver for {self.request_id}")
        self.status, self.decided_at, self.note = outcome, at, note
        self.history.append(f"{at.isoformat()} {outcome} by {by}")


def open_request(
    expense: Expense, employee: Employee, policy: ExpensePolicy, request_id: str
):
    """Create an approval request if and only if the policy says the line needs one."""
    if not policy.requires_approval(expense):
        return None
    if employee.manager_id is None:
        raise ValueError(f"{employee.employee_id} has no manager to approve")
    return ApprovalRequest(
        request_id, expense.expense_id, employee.manager_id, policy.version
    )
