"""Data access: read the EP-7 revisions published by the Controller
(Kestrel Ridge, fictional).

Each revision is one JSON file. A folder of them is the policy's whole history.
"""

import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .policy import ExpensePolicy, PolicySchedule


class PolicyUnavailable(Exception):
    """The policy could not be read, so no policy decision can be made."""


def load_policy(path: Path) -> ExpensePolicy:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        director_limit = data.get("director_approval_limit")
        return ExpensePolicy(
            version=data["version"],
            effective=date.fromisoformat(data["effective"]),
            approval_limit=Decimal(data["approval_limit"]),
            director_approval_limit=Decimal(director_limit) if director_limit else None,
            approval_at_any_amount=frozenset(data.get("approval_at_any_amount", [])),
            director_approver=data.get("director_approver"),
            receipt_limit=Decimal(data["receipt_limit"]),
            meal_limit_per_person=Decimal(data["meal_limit_per_person"]),
            submission_window_days=int(data["submission_window_days"]),
        )
    except (OSError, ValueError, KeyError, TypeError, InvalidOperation) as error:
        raise PolicyUnavailable(
            f"cannot read the expense policy ({type(error).__name__})"
        ) from error


def load_policies(folder: Path) -> PolicySchedule:
    """Every revision in the folder. Two revisions may not start on the same day."""
    revisions = tuple(load_policy(path) for path in sorted(folder.glob("*.json")))
    if not revisions:
        raise PolicyUnavailable(f"no policy revisions in {folder.name}")
    starts = [p.effective for p in revisions]
    if len(set(starts)) != len(starts):
        raise PolicyUnavailable("two policy revisions take effect on the same day")
    return PolicySchedule(revisions)
