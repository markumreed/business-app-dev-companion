"""Run the automated accessibility checks on v1.3's and v1.4's pages (fictional)."""

import textwrap
from pathlib import Path

from a11y_check import report
from expense_app.web_pages import FieldError, entry_page

HERE = Path(__file__).parent
TYPED = {"employee": "E-114", "date": "2027-05-20", "category": "client_entertainment",
         "total": "$48.20", "tip": "7.20"}  # fmt: skip

report(
    "v1.3 form (before_form.html)",
    (HERE / "before_form.html").read_text(encoding="utf-8"),
)
report("v1.4 entry page", entry_page({}))
error = FieldError(
    "total", "Total paid, including tax and tip must be a number like 42.50."
)
report("v1.4 entry page after an error", entry_page(TYPED, error))
NOT_CHECKED = (
    "Not checked here: target size, reflow at 320 CSS pixels, contrast, keyboard "
    "order, what a screen reader announces, and whether the words make sense to the "
    "people using them."
)
print(textwrap.fill(NOT_CHECKED, 88))
