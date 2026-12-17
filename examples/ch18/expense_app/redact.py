"""Defect reports without personal data (v1.6, fictional case).

Replaces what directly identifies people in text that is about to leave the team:
employees' full and first names, employee IDs, email addresses, and card numbers or
their last digits. It is a backstop, not a guarantee. It misses names written any other
way, and what it leaves, such as a city, a date, and an amount, can still point to one
person. A report should describe a made-up line that shows the same defect.
"""

import re
from collections.abc import Iterable

from .domain import Employee

EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
CARD_NUMBER = re.compile(r"\b\d(?:[ -]?\d){12,18}\b")
CARD_DIGITS = re.compile(
    r"\b(card|visa|mastercard|amex)\b([^.\n]{0,25}?)\b\d{4}\b", re.I
)
EMPLOYEE_ID = re.compile(r"\bE-\d{3}\b")


def redact(text: str, people: Iterable[Employee]) -> str:
    text = EMAIL.sub("[email]", text)
    text = CARD_NUMBER.sub("[card number]", text)
    text = CARD_DIGITS.sub(lambda m: f"{m[1]}{m[2]}[digits]", text)
    text = EMPLOYEE_ID.sub("[employee ID]", text)
    names = {p.name for p in people} | {p.name.split()[0] for p in people}
    for name in sorted(names, key=len, reverse=True):  # full names first
        text = re.sub(rf"\b{re.escape(name)}\b", "[name]", text)
    return text
