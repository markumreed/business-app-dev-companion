"""Domain layer: Kestrel Ridge Outfitters' expense rules (fictional), application v1.1.

Nothing here reads files, talks to a network, or prints.
v1.0: rules 7.2 and 7.3 apply to the U.S.-dollar total, converted first (rule 7.7, A6).
v1.1: the policy and its revisions moved to policy.py. v1.2: no change here.
v1.7.1: today's date is the company's date, whatever clock the server keeps.
"""

from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from decimal import ROUND_HALF_UP, Decimal
from zoneinfo import ZoneInfo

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
# v1.7.1 (Renée Okafor, July 8): an expense's dates are dates at headquarters
COMPANY_TIME = ZoneInfo("America/Denver")


def company_today(now: datetime | None = None) -> date:
    """Today's date at headquarters, at the moment `now` (with its time zone)."""
    return (now or datetime.now(UTC)).astimezone(COMPANY_TIME).date()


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
