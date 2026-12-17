"""Theo brings main into his branch, and Git stops at a conflict (April 20; fictional).

Both branches changed the report's header line. Git cannot know which version is
right, so it marks the lines and waits. The resolution keeps both changes, the
tests from both branches confirm it, and Sam merges pull request #4.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

from branch_demo import history_to_first_merge, merge_args
from history_tools import attempt, git, put, show

THEO, SAM = "2027-04-20T11:40:00-06:00", "2027-04-20T14:10:00-06:00"


def conflicted_part(path: Path) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next(i for i, text in enumerate(lines) if text.startswith("<<<<<<<"))
    end = next(i for i, text in enumerate(lines) if text.startswith(">>>>>>>"))
    return "\n".join(lines[start : end + 1])


def run(repo: Path, *command: str) -> str:
    result = subprocess.run(
        [sys.executable, *command], cwd=repo, capture_output=True, text=True
    )
    return result.stdout


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        repo = history_to_first_merge(Path(folder))
        git(repo, "switch", "-q", "report/input-name", who="theo", when=THEO)
        print("$ git merge main")
        code, output = attempt(repo, "merge", "main", who="theo", when=THEO)
        print(output, end="")
        show(repo, "status", "--short")
        print("screen.py, between the markers:")
        print(conflicted_part(repo / "screen.py"))

        put(repo, "screen_both.py", "screen.py")  # Theo keeps both changes
        show(repo, "add", "screen.py", who="theo", when=THEO)
        show(repo, "commit", "--no-edit", "-q", who="theo", when=THEO)
        print("$ python -m pytest -q")
        tests = run(repo, "-m", "pytest", "-q", "-p", "no:cacheprovider")
        print(tests.splitlines()[-1].split(" in ")[0])

        git(repo, "switch", "-q", "main", who="sam", when=SAM)
        git(repo, *merge_args(4, "report/input-name"), who="sam", when=SAM)
        print("$ python screen.py lines.csv")
        print(run(repo, "screen.py", "lines.csv").splitlines()[0])
        show(
            repo,
            "log",
            "--graph",
            "--format=%h %an: %s",
            "v0.8.1..",
            who="sam",
            when=SAM,
        )


if __name__ == "__main__":
    main()
