"""What changed in v1.0's tests on the way to v1.1? Every changed line (fictional)."""

import difflib
from pathlib import Path

HERE = Path(__file__).parent
OLD = HERE.parent / "ch11"
CARRIED = [
    "conftest.py",
    "test_rates.py",
    "test_services.py",
    "test_interfaces.py",
    "test_config.py",
]

changed_asserts = 0
for name in CARRIED:
    before = (OLD / name).read_text(encoding="utf-8").splitlines()
    after = (HERE / name).read_text(encoding="utf-8").splitlines()
    lines = [
        line
        for line in difflib.unified_diff(before, after, lineterm="", n=0)
        if line[:1] in "+-" and not line.startswith(("+++", "---"))
    ]
    print(f"{name}: {len(lines)} changed lines")
    for line in lines:
        print(f"  {line}")
    changed_asserts += sum("assert" in line for line in lines)
print(f"Changed lines containing an assertion: {changed_asserts}")
