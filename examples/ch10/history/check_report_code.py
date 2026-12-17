"""NFR-3: the report header names the commit its code came from (April 19)."""

import subprocess
import sys


def first_line(*command: str) -> str:
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    return result.stdout.splitlines()[0]


def test_header_names_the_commit() -> None:
    commit = first_line("git", "rev-parse", "--short", "HEAD")
    header = first_line(sys.executable, "screen.py", "lines.csv")
    assert f"code {commit}" in header
