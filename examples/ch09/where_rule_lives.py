"""Where does the approval rule live? (Chapter 9) Search the project; don't only ask.

Prints every line of the project's Python, JSON, and SQL files that mentions a term
(by default the approval limit), with its file and line number, as `grep -n` would.
Test files are skipped: they mention the rule in order to check it.
"""

import sys
from pathlib import Path

HERE = Path(__file__).parent


def mentions(term: str) -> list[tuple[str, int, str]]:
    found = []
    for path in sorted(HERE.iterdir()):
        skip = path.name.startswith("test_") or path.name == Path(__file__).name
        if skip or path.suffix not in {".py", ".json", ".sql"}:
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        for number, line in enumerate(lines, start=1):
            if term in line:
                found.append((path.name, number, line.strip()))
    return found


if __name__ == "__main__":
    term = sys.argv[1] if len(sys.argv) > 1 else "approval_limit"
    for name, number, line in mentions(term):
        print(f"{name}, line {number}:\n    {line}")
