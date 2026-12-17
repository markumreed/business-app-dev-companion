"""An assistant's draft approval step (a constructed teaching example). Not used."""

from pathlib import Path

from expense_model import ApprovalRequest, Employee, Expense, open_request
from policy_source import PolicyUnavailable, load_policy


def approval_step(
    expense: Expense, employee: Employee, policy_path: Path, request_id: str
) -> ApprovalRequest | None:
    """Open an approval request when EP-7 requires one."""
    try:
        policy = load_policy(policy_path)
    except PolicyUnavailable:
        # If the policy can't be loaded, don't block the employee's submission.
        return None
    return open_request(expense, employee, policy, request_id)
