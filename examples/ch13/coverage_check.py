"""Line coverage of the rules (policy.py and domain.py) under one test
file, using sys.monitoring.

    python coverage_check.py                       both suites, each in its own process
    python coverage_check.py assistant_suite.py    one suite

A line counts as covered if it ran at least once while the tests ran. Nothing else is
measured: not whether any test checked what the line did.
"""

import contextlib
import io
import subprocess
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGETS = [HERE / "expense_app" / "policy.py", HERE / "expense_app" / "domain.py"]
SUITES = {
    "assistant_suite.py": "The assistant's tests",
    "test_plan_cases.py": "The test plan",
}


def executable_lines(path: Path) -> set[int]:
    """Every line the compiler generated code for: the lines that could run."""
    found, pending = (
        set(),
        [compile(path.read_text(encoding="utf-8"), str(path), "exec")],
    )
    while pending:
        code = pending.pop()
        found.update(line for _, _, line in code.co_lines() if line)
        pending.extend(const for const in code.co_consts if hasattr(const, "co_lines"))
    return found


def measure(suite: str) -> None:
    import pytest  # imported here so only this process loads it

    targets = {str(path): path for path in TARGETS}
    ran: dict[str, set[int]] = {name: set() for name in targets}
    monitoring = sys.monitoring
    tool = monitoring.COVERAGE_ID

    def on_line(code, line: int):
        if code.co_filename in ran:
            ran[code.co_filename].add(line)
        return monitoring.DISABLE  # each line needs reporting only once

    monitoring.use_tool_id(tool, "line coverage")
    monitoring.register_callback(tool, monitoring.events.LINE, on_line)
    monitoring.set_events(tool, monitoring.events.LINE)
    # keep pytest's own report out of ours
    with contextlib.redirect_stdout(io.StringIO()):
        result = pytest.main(["-q", "-p", "no:cacheprovider", suite])
    monitoring.set_events(tool, 0)
    monitoring.free_tool_id(tool)

    print(f"{SUITES[suite]} ({suite}): {'all pass' if result == 0 else 'FAILURES'}")
    for name, path in targets.items():
        possible = executable_lines(path)
        covered = ran[name] & possible
        missed = sorted(possible - covered)
        share = 100 * len(covered) / len(possible)
        print(
            f"  {path.name:<10} {len(covered):>3} of {len(possible)} "
            f"lines run ({share:.0f}%)"
        )
        if missed:
            lines = f"not run: line{'s' * (len(missed) > 1)} " + ", ".join(
                map(str, missed)
            )
            print(
                textwrap.fill(
                    lines, 90, initial_indent=" " * 13, subsequent_indent=" " * 13
                )
            )


if len(sys.argv) > 1:
    measure(sys.argv[1])
else:
    for suite in SUITES:
        run = [sys.executable, __file__, suite]
        report = subprocess.run(
            run, cwd=HERE, capture_output=True, text=True, check=True
        )
        print(report.stdout, end="")
