"""Run the v0.6 command-line tool as Jun would, on a copy of the (fictional) data."""

import os
import shlex
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

from expense_db import connect, load_datasets

HERE = Path(__file__).parent
SESSION = [
    "submit --employee E-114 --date 2027-04-12 --category lodging --amount 462.13 "
    "--tax 37.87 --receipt --submitted 2027-04-13",
    "submit --employee E-114 --date 2027-04-12 --category meals --amount 41.60 "
    "--tax 3.33 --tip 8.32 --submitted 2027-04-13",
    "submit --employee E-114 --date 2027-04-13 --category supplies --amount 1,250.00",
    "list --employee E-114 --since 2027-03-15",
]


def as_typed(command: str) -> str:
    """The command as a person would type it, continued with \\ past 86 characters."""
    lines = textwrap.wrap(f"$ expense {command}", 86, subsequent_indent="    ")
    return " \\\n".join(lines)


with tempfile.TemporaryDirectory() as folder:
    db = Path(folder) / "expenses.db"
    con = connect(db)
    load_datasets(con, HERE.parents[1] / "datasets")
    con.close()
    for command in SESSION:
        print(as_typed(command))
        program = [
            sys.executable,
            "expense_cli.py",
            "--db",
            str(db),
            *shlex.split(command),
        ]
        # argparse wraps its usage text to the terminal width
        env = {**os.environ, "COLUMNS": "80"}
        result = subprocess.run(
            program, cwd=HERE, capture_output=True, text=True, env=env
        )
        print(result.stdout + result.stderr, end="")
