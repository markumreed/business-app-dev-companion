"""Policy revisions as data (Chapter 7): an ExpensePolicy made from a
record, not from new code.

The field names match the policy file Chapter 11 reads. Money arrives as text, such as
"500.00", so that no binary fraction can creep in; a record that breaks a rule is
refused before it is used.
"""

from decimal import Decimal, InvalidOperation

from expense_model import ExpensePolicy

MONEY_FIELDS = ("approval_limit", "receipt_limit", "meal_limit_per_person")


def policy_from_record(record: dict) -> ExpensePolicy:
    """The policy a record describes; a ValueError names an unusable record's field."""
    version = str(record.get("version", "")).strip()
    if not version:
        raise ValueError("version: every revision needs one, so decisions can cite it")
    limits = {}
    for name in MONEY_FIELDS:
        text = record.get(name)
        if not isinstance(text, str):
            raise ValueError(f"{name}: money must be written as text, like '500.00'")
        try:
            limits[name] = Decimal(text)
        except InvalidOperation:
            raise ValueError(f"{name}: {text!r} is not an amount") from None
        if not limits[name].is_finite() or limits[name] <= 0:
            raise ValueError(f"{name}: must be more than zero")
    days = record.get("submission_window_days")
    if not isinstance(days, int) or isinstance(days, bool) or days <= 0:
        raise ValueError("submission_window_days: must be a whole number of days")
    return ExpensePolicy(version=version, submission_window_days=days, **limits)
