"""Steps 7 to 9 of the repair: the same tests against the preserved v1.2.1
and the repaired v1.3.

Each version runs in a throwaway copy of this folder (sandbox.py),
so neither is changed.
"""

from sandbox import HERE, copy_with, pytest_summary

VERSIONS = {"v1.2.1": HERE / "before" / "expense_app", "v1.3": HERE / "expense_app"}
NEEDED = [
    "test_defects.py",
    "find_rule_calls.py",
    "card_feed_2027-05-12.csv",
    "card_feed.csv",
    "scenarios.py",
    *(path.name for path in HERE.glob("test_*.py")),
]
CHECKS = [
    ("Step 7, the original failing tests", ["test_defects.py", "-k", "d1_ or d2_"]),
    ("Step 8, the tests that passed before", ["--ignore=test_defects.py"]),
    ("Step 9, the additional tests", ["test_defects.py", "-k", "not d1_ and not d2_"]),
]

for label, app in VERSIONS.items():
    with copy_with(app, *NEEDED) as copy:
        print(label)
        for check, args in CHECKS:
            print(f"  {check:<40}{pytest_summary(copy, *args)}")
