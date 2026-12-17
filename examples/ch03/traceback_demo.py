"""A text amount reaches weekly_summary (Chapter 3).

A line read from a file arrives as text unless someone converts it. The program catches
the error only to print the traceback Python would print, with folder names removed so
that it reads the same on every machine.
"""

import os
import traceback
from decimal import Decimal
from pathlib import Path

from expense_rules import weekly_summary

week = [
    {"id": "X-0301", "amount": Decimal("42.10")},
    {"id": "X-0302", "amount": "80.00"},  # read from a file and never converted
]

try:
    weekly_summary(week)
except TypeError as error:
    report = "".join(traceback.format_exception(error))
    print(report.replace(str(Path(__file__).parent) + os.sep, ""), end="")
