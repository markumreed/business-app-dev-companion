"""Replay every dataset line, January 4 to March 25, 2027, under v1.0 and v1.1."""

import csv
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
EMPLOYEES = HERE.parents[1] / "datasets" / "employees.csv"
with EMPLOYEES.open(encoding="utf-8") as f:
    NAMES = {row["employee_id"]: row["name"] for row in csv.DictReader(f)}


def decisions(*args: str) -> dict[str, str]:
    run = [sys.executable, "decide.py", *args]
    out = subprocess.run(
        run, cwd=HERE, capture_output=True, text=True, check=True
    ).stdout
    return {line.split(",")[0]: line.split(",", 2)[2] for line in out.splitlines()}


def approvals(result: dict[str, str]) -> int:
    return sum(outcome.startswith("approval") for outcome in result.values())


v10 = decisions("../ch11", "dataset")
v11 = decisions(".", "dataset")
what_if = decisions(".", "dataset", "--cr12-all")
print(f"Approval requests for the {len(v10)} dataset lines:")
for label, result in [
    ("v1.0", v10),
    ("v1.1, CR-12 effective July 1", v11),
    ("v1.1, if CR-12 had applied all quarter", what_if),
]:
    changed = sum(result[key] != v10[key] for key in v10)
    print(
        f"  {label:<40}{approvals(result):>3}   lines decided differently "
        f"from v1.0: {changed}"
    )

by_approver = defaultdict(list)
for key in v10:
    if what_if[key] != v10[key]:
        by_approver[what_if[key].split()[1]].append(key)
print("\nLines CR-12 would add, by approver:")
for approver, keys in sorted(by_approver.items()):
    print(f"  {approver} {NAMES[approver]:<18}{len(keys)}  {', '.join(keys)}")
