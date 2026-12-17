"""Run test plan case A-03 with pytest's --setup-show option and print what pytest
reports: each fixture set up before the test and torn down after it, in order.

Two parts are shortened to fit: the case's full value becomes its ID, and the list
of fixtures pytest prints after the test's name is left out.
"""

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
CASE = "test_plan_cases.py::test_plan_case[A-03]"
PYTEST = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]

run = subprocess.run(
    [*PYTEST, "--setup-show", CASE],
    cwd=HERE,
    capture_output=True,
    text=True,
    check=False,
)
print(f"pytest --setup-show {CASE}")
for line in run.stdout.splitlines():
    if "SETUP" not in line and "TEARDOWN" not in line and "::" not in line:
        continue
    line = re.sub(r"case\[Case\(case_id='([^']+)'.*\)\]", r"case[\1]", line)
    line = re.sub(r"\S*::(\S+) \(fixtures used: [^)]*\) \.$", r"\1 passed", line)
    print("  " + line.strip() if line.startswith(" ") else line.strip())
