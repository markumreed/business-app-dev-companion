"""Domain layer: Kestrel Ridge Outfitters' expense rules (fictional), application v1.0.

Nothing here reads files, talks to a network, or prints. ExpensePolicy owns every
EP-7 limit. v1.0: rules 7.2 and 7.3 apply to the U.S.-dollar total, converted
first (rule 7.7, A6).
"""

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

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
CENT = Decimal("0.01")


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
        if (
            len(self.currency) != 3
            or not self.currency.isalpha()
            or not self.currency.isupper()
        ):
            raise ValueError(f"not an ISO 4217 currency code: {self.currency!r}")
        if self.attendees < 1:
            raise ValueError("at least one attendee")
        if self.submitted_date is not None and self.submitted_date < self.expense_date:
            raise ValueError("submitted before the expense date")

    @property
    def total_paid(self) -> Decimal:
        """A3: rules apply to everything paid for the line."""
        return self.amount + self.tax + self.tip


@dataclass(frozen=True)
class Rate:
    """U.S. dollars per unit of a currency, as the bank published it for a date (A6)."""

    currency: str
    on: date
    usd_per_unit: Decimal


def usd_total(expense: Expense, rate: Rate | None) -> Decimal:
    """Rule 7.7: the line's total in U.S. dollars at the bank's rate for its date."""
    if expense.currency == "USD":
        return expense.total_paid
    if rate is None or (rate.currency, rate.on) != (
        expense.currency,
        expense.expense_date,
    ):
        raise ValueError(
            f"{expense.expense_id} needs the {expense.currency} rate for "
            f"{expense.expense_date}"
        )
    return (expense.total_paid * rate.usd_per_unit).quantize(
        CENT, rounding=ROUND_HALF_UP
    )


@dataclass(frozen=True)
class ExpensePolicy:
    """EP-7 as decided by the Controller. The single source of truth for every limit."""

    version: str
    approval_limit: Decimal = Decimal("500.00")
    receipt_limit: Decimal = Decimal("75.00")
    meal_limit_per_person: Decimal = Decimal("60.00")
    submission_window_days: int = 60

    def requires_approval(self, total_usd: Decimal) -> bool:
        # 7.2: inclusive (A1), in U.S. dollars (7.7)
        return total_usd >= self.approval_limit

    def requires_receipt(self, total_usd: Decimal) -> bool:
        # 7.3: exclusive (A4), in U.S. dollars (7.7)
        return total_usd > self.receipt_limit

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
    expense: Expense,
    total_usd: Decimal,
    employee: Employee,
    policy: ExpensePolicy,
    request_id: str,
) -> ApprovalRequest | None:
    """Create an approval request if and only if the policy says the line needs one."""
    if not policy.requires_approval(total_usd):
        return None
    if employee.manager_id is None:
        raise ValueError(f"{employee.employee_id} has no manager to approve")
    return ApprovalRequest(
        request_id, expense.expense_id, employee.manager_id, policy.version
    )
