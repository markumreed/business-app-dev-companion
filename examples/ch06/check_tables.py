"""Check the team's decision table and an AI draft of it against the boundary points."""

from decimal import Decimal

from decision_table import BOUNDARY_POINTS, EP7_TABLE, check_table

# Drafted by an AI assistant from the policy text (see the chapter).
# Compare R2's upper end.
AI_TABLE = [
    ("R1", Decimal("0.00"), True, Decimal("75.00"), True, False, False),
    ("R2", Decimal("75.00"), False, Decimal("500.00"), True, False, True),
    ("R3", Decimal("500.00"), True, None, False, True, True),
]

for name, table in (("Team table", EP7_TABLE), ("AI-drafted table", AI_TABLE)):
    problems = check_table(table, BOUNDARY_POINTS)
    print(f"{name}: {'complete and unambiguous' if not problems else 'PROBLEMS FOUND'}")
    for problem in problems:
        print("  ", problem)
