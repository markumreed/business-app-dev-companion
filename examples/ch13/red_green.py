"""Test-first: the new invalid-input tests against v1.1 (red), then v1.2 (green)."""

import subprocess
import sys

from sandbox import HERE, copy_with, pytest_summary

VERSIONS = {"v1.1": HERE.parent / "ch12" / "expense_app", "v1.2": HERE / "expense_app"}
PROBE = """
import inspect, sqlite3
from datetime import date
from pathlib import Path
from expense_app.policy_source import load_policies
from expense_app.storage import connect, load_datasets
from expense_app.web_form import handle_submission
con = connect(Path("probe.db")); load_datasets(con, Path("../../datasets"))
policies = load_policies(Path("policies"))
lunch = {"employee": "E-117", "date": "2027-04-12", "category": "meals",
         "amount": "42.00"}
takes_today = "today" in inspect.signature(handle_submission).parameters  # v1.2 only
today = {"today": date(2027, 5, 6)} if takes_today else {}
changes = [{"amount": "$42.00"}, {"amount": "1E+3"}, {"date": None},
           {"date": "2027-07-06"}]
for change in changes:
    form = {k: v for k, v in {**lunch, **change}.items() if v is not None}
    print(*handle_submission(form, con, policies, None, **today), sep="  ")
"""
INPUTS = [
    'amount "$42.00"',
    'amount "1E+3"',
    "no date",
    'date "2027-07-06" (today is May 6)',
]

said = {}
for label, app in VERSIONS.items():
    with copy_with(app, "test_invalid_input.py") as copy:
        print(
            f"test_invalid_input.py on {label}: "
            f"{pytest_summary(copy, 'test_invalid_input.py')}"
        )
        probe = [sys.executable, "-c", PROBE]
        run = subprocess.run(probe, cwd=copy, capture_output=True, text=True)
        said[label] = run.stdout.split("\n")
for i, typed in enumerate(INPUTS):
    print(f"\n{typed}")
    for label in VERSIONS:
        print(f"  {label}  {said[label][i]}")
