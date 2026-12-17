"""An assistant's implementation of CR-12 (a constructed teaching example). Do not use.

Kofi asked: "Implement CR-12 (a) and (b) in ExpensePolicy.requires_approval,"
pasting CR-12 and the refactored domain.py. The method below is the assistant's
answer; the rest is v1.1's.
"""

from dataclasses import fields
from decimal import Decimal
from pathlib import Path

from expense_app.domain import Employee, Expense
from expense_app.policy import ExpensePolicy, PolicySchedule
from expense_app.policy_source import load_policies


class AssistantPolicy(ExpensePolicy):
    def requires_approval(
        self, expense: Expense, employee: Employee, total_usd: Decimal
    ) -> bool:
        # CR-12(b): client entertainment always requires approval
        if expense.category == "client_entertainment":
            return True
        # CR-12(a): regional directors have a higher limit
        if employee.role == "regional_director":
            return total_usd > Decimal("750.00")
        # use a strict comparison, consistent with requires_receipt
        return total_usd > self.approval_limit


def assistant_schedule() -> PolicySchedule:
    """The real EP-7 revisions, with the assistant's method deciding approval."""
    real = load_policies(Path(__file__).with_name("policies"))
    as_assistant = (
        AssistantPolicy(**{f.name: getattr(p, f.name) for f in fields(p)})
        for p in real.revisions
    )
    return PolicySchedule(tuple(as_assistant))
