"""Run each suite against each mutant. A suite "kills" a mutant if at least
one of its tests fails.

Each mutant is made in a throwaway copy of this folder (sandbox.py),
never in the real code.
"""

from mutants import MUTANTS
from sandbox import HERE, copy_with, passes

SUITES = {"assistant_suite.py": "Assistant", "test_plan_cases.py": "Test plan"}

with copy_with(HERE / "expense_app", *SUITES) as copy:
    assert all(passes(copy, suite) for suite in SUITES), (
        "both suites must pass unmutated"
    )
    killed = dict.fromkeys(SUITES, 0)
    heading = "".join(f"{label:<11}" for label in SUITES.values())
    print(f"{'Mutant':<7}{'Change':<43}{'Breaks':<16}{heading}".rstrip())
    for mutant in MUTANTS:
        target = copy / "expense_app" / mutant.file
        original = target.read_text(encoding="utf-8")
        mutated = original
        for old, new in mutant.edits:
            assert mutated.count(old) == 1, (
                f"{mutant.mutant_id}: {old!r} not found once"
            )
            mutated = mutated.replace(old, new)
        target.write_text(mutated, encoding="utf-8")
        row = f"{mutant.mutant_id:<7}{mutant.change:<43}{mutant.breaks:<16}"
        for suite in SUITES:
            caught = not passes(copy, suite)
            killed[suite] += caught
            row += f"{'killed' if caught else 'survived':<11}"
        print(row.rstrip())
        target.write_text(original, encoding="utf-8")
    totals = "".join(f"{f'{n} of {len(MUTANTS)}':<11}" for n in killed.values())
    print(f"{'Killed':<66}{totals}".rstrip())
