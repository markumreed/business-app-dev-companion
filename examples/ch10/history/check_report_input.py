"""The report header names the file it screened (Marcus's request, April 20)."""

import subprocess
import sys


def test_header_names_the_input_file() -> None:
    result = subprocess.run(
        [sys.executable, "screen.py", "lines.csv"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.splitlines()[0].endswith(" for lines.csv")
