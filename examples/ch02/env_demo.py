"""Run data_folder.py twice, as two terminals would: without
EXPENSE_DATA_DIR, then with it set.

Each run is a new process that receives a copy of the environment it was started with.
"""

import os
import subprocess
import sys
from pathlib import Path

PROGRAM = Path(__file__).with_name("data_folder.py")
base = {name: value for name, value in os.environ.items() if name != "EXPENSE_DATA_DIR"}

for label, extra in [
    ("Not set", {}),
    ("EXPENSE_DATA_DIR=shared/expenses", {"EXPENSE_DATA_DIR": "shared/expenses"}),
]:
    result = subprocess.run(
        [sys.executable, str(PROGRAM)],
        env=base | extra,
        capture_output=True,
        text=True,
        check=True,
    )
    print(f"{label + ':':34} {result.stdout.strip()}")
