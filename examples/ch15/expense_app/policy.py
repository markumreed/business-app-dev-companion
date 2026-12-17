"""Domain layer: EP-7, Kestrel Ridge Outfitters' expense policy
(fictional), application v1.2.

Each revision of EP-7 is one ExpensePolicy, the single source of its limits. CR-12: a
revision applies from its effective date; approval depends on who submitted the line and
its category; a regional director's lines have an approver (A10). v1.2: no change here.
"""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .domain import ApprovalRequest, Employee, Expense


@dataclass(frozen=True)
class ExpensePolicy:
    """One revision of EP-7, as decided: the single source of every limit."""

    version: str
    effective: date
    approval_limit: Decimal = Decimal("500.00")
    director_approval_limit: Decimal | None = None  # CR-12(a); None: same as everyone's
    approval_at_any_amount: frozenset[str] = frozenset()  # CR-12(b): categories
    # A10: who approves a regional director's lines
    director_approver: str | None = None
    receipt_limit: Decimal = Decimal("75.00")
    meal_limit_per_person: Decimal = Decimal("60.00")
    submission_window_days: int = 60

    def approval_limit_for(self, employee: Employee) -> Decimal:
        if (
            employee.role == "regional_director"
            and self.director_approval_limit is not None
        ):
            return self.director_approval_limit
        return self.approval_limit

    def requires_approval(
        self, expense: Expense, employee: Employee, total_usd: Decimal
    ) -> bool:
        if expense.category in self.approval_at_any_amount:
            return True
        # 7.2: inclusive (A1), in USD (7.7)
        return total_usd >= self.approval_limit_for(employee)

    def approver_for(self, employee: Employee) -> str:
        if employee.manager_id:
            return employee.manager_id
        if employee.role == "regional_director" and self.director_approver:
            return self.director_approver
        raise ValueError(f"no approver on record for {employee.employee_id}")

    def requires_receipt(self, total_usd: Decimal) -> bool:
        # 7.3: exclusive (A4), in U.S. dollars (7.7)
        return total_usd > self.receipt_limit

    def submitted_in_time(self, expense: Expense, submitted: date) -> bool:
        # A5
        return (submitted - expense.expense_date).days <= self.submission_window_days


@dataclass(frozen=True)
class PolicySchedule:
    """Every revision of EP-7, each in force from its effective date until the next."""

    revisions: tuple[ExpensePolicy, ...]

    def in_effect_on(self, day: date) -> ExpensePolicy:
        started = [p for p in self.revisions if p.effective <= day]
        if not started:
            raise LookupError(f"no revision of EP-7 is in effect on {day}")
        return max(started, key=lambda p: p.effective)


def open_request(
    expense: Expense,
    total_usd: Decimal,
    employee: Employee,
    policy: ExpensePolicy,
    request_id: str,
) -> ApprovalRequest | None:
    """Create an approval request if and only if the policy says the line needs one."""
    if not policy.requires_approval(expense, employee, total_usd):
        return None
    approver = policy.approver_for(employee)
    return ApprovalRequest(request_id, expense.expense_id, approver, policy.version)
