"""Replay what each participant typed through the code they used, on a session copy.

Round 1 used the v1.3 page, which posts to web_form.handle_submission. Round 2 used the
v1.4 prototype's "Check this line", which calls preview_expense. The typing is simulated
(fictional case); the responses below come from running the application.
"""

import csv
from datetime import date
from pathlib import Path

from expense_app.preview import preview_expense
from expense_app.web_form import handle_submission
from expense_app.web_pages import FieldError, read_line
from session_copy import session_copy

HERE = Path(__file__).parent
# From EP-7 and the scenario cards, not from the application.
ORACLE = {
    "T1": "48.20 USD, approval not required",
    "T2": "489.26 USD, approval not required",
}


def response(row: dict[str, str], con, policies, rates) -> str:
    today = date.fromisoformat(row["day"])
    if row["action"] == "none":
        return "not sent"
    if row["round"] == "1":
        return handle_submission(row, con, policies, rates, today)[1]
    try:
        preview = preview_expense(con, policies, rates, **read_line(row, today))
    except FieldError as error:
        return f"Not saved yet: {error}"
    needed = "required" if preview.approver else "not required"
    return f"Preview: {preview.total_usd} USD, approval {needed}"


def verdict(row: dict[str, str], said: str) -> str:
    if said.startswith(("Not saved", "not sent")):
        return ""
    return "right" if said.endswith(ORACLE[row["task"]]) else "WRONG"


if __name__ == "__main__":
    with (HERE / "attempts.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for number in ("1", "2"):
        with session_copy() as (con, policies, rates):
            for row in (r for r in rows if r["round"] == number):
                said = response(row, con, policies, rates)
                where = f"{row['participant']} {row['task']}.{row['attempt']}"
                print(f"{where}  {said}  {verdict(row, said)}".rstrip())
