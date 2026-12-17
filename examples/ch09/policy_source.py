"""Read the policy the Controller's office publishes (Kestrel Ridge, fictional)."""

import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

from expense_model import ExpensePolicy


class PolicyUnavailable(Exception):
    """The policy could not be read, so no policy decision can be made."""


def load_policy(path: Path) -> ExpensePolicy:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return ExpensePolicy(
            version=data["version"],
            approval_limit=Decimal(data["approval_limit"]),
            receipt_limit=Decimal(data["receipt_limit"]),
            meal_limit_per_person=Decimal(data["meal_limit_per_person"]),
            submission_window_days=int(data["submission_window_days"]),
        )
    except (OSError, ValueError, KeyError, TypeError, InvalidOperation) as error:
        raise PolicyUnavailable(
            f"cannot read the expense policy ({type(error).__name__})"
        ) from error
