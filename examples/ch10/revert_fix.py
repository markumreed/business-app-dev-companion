"""Fix the rule on a branch with a revert and a regression test; merge after review."""

import subprocess
import sys
import tempfile
from pathlib import Path

from history_tools import build, commit_of, git, put, show

MESSAGE = """Revert "Tidy up policy checks"

This reverts commit {tidy}.
Rule 7.2 applies to the total paid, including tax and tip (A3, decided
March 17). The tidy-up compared the pre-tax amount, so X-1042 ($462.13 +
$37.87 tax) and X-1203 stopped requiring approval.
"""


def fix(repo: Path) -> None:
    """Revert the tidy-up on a branch, add regression tests, merge as v0.8.1."""
    tidy = commit_of(repo, "Tidy up policy checks")
    when = "2027-04-19T10:05:00-06:00"
    git(repo, "switch", "-q", "-c", "fix/rule-7-2", when=when)
    git(repo, "revert", "--no-commit", tidy, when=when)
    git(repo, "commit", "-q", "-m", MESSAGE.format(tidy=tidy), when=when)
    put(repo, "rule_7_2_regression.py", "test_rules.py")
    git(repo, "add", "test_rules.py")
    git(
        repo,
        "commit",
        "-q",
        "-m",
        "Add regression tests: rule 7.2 uses the total paid",
        when="2027-04-19T10:20:00-06:00",
    )

    # Reviewed and approved as pull request #2; Sam merges it.
    merged = "2027-04-19T14:30:00-06:00"
    git(repo, "switch", "-q", "main", who="sam", when=merged)
    git(
        repo,
        "merge",
        "-q",
        "--no-ff",
        "fix/rule-7-2",
        "-m",
        "Merge pull request #2 from fix/rule-7-2",
        who="sam",
        when=merged,
    )
    git(repo, "tag", "v0.8.1")


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        repo = build(Path(folder))
        fix(repo)
        show(repo, "log", "--graph", "--decorate-refs=tags", "--format=%h %an: %s%d")
        tests = [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "test_rules.py",
        ]
        result = subprocess.run(tests, cwd=repo, capture_output=True, text=True)
        print("$ python -m pytest -q test_rules.py")
        print(result.stdout.splitlines()[-1].split(" in ")[0])


if __name__ == "__main__":
    main()
