"""Apply the assistant's change to v1.2.1; judge it by EP-7, not only by the test."""

import json
import subprocess
import sys

from ai_fix import CHANGE, DECISION, IMPORTS, THEOS_TEST
from sandbox import HERE, copy_with, pytest_summary

ROWS = {
    "Jun's dinner, $470.00 charged incl. $40.00": "C-60405,E-114,2027-05-11,"
    "client_entertainment,470.00,40.00,USD,x",
    "A $540.00 hotel, no gratuity": "C-2,E-114,2027-05-11,lodging,540.00,0.00,USD,x",
    "Sofia's EUR 480.00 Lyon hotel": (
        "C-60407,E-115,2027-05-06,lodging,480.00,0.00,EUR,x"
    ),
}

with copy_with(HERE / "before" / "expense_app", "night.py", "runs.py") as copy:
    module = copy / "expense_app" / "nightly_import.py"
    text = module.read_text(encoding="utf-8")
    for old, new in (CHANGE, DECISION, IMPORTS):
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    module.write_text(text, encoding="utf-8")
    test = "from expense_app.nightly_import import run_import\n" + THEOS_TEST
    (copy / "test_theo.py").write_text(test, encoding="utf-8")
    print(
        "Theo's test with the assistant's change: "
        f"{pytest_summary(copy, 'test_theo.py')}"
    )
    feed = copy / "feed.csv"
    header = "card_ref,employee_id,date,category,charged,gratuity,currency,description"
    feed.write_text("\n".join([header, *ROWS.values()]) + "\n", encoding="utf-8")
    command = [sys.executable, str(copy / "night.py"), ".", str(feed)]
    lines = subprocess.run(command, capture_output=True, text=True, check=True).stdout
    for label, result in zip(ROWS, map(json.loads, lines.splitlines()), strict=True):
        approval = "approval" if result["approval"] else "no approval"
        print(f"  {label:<44}recorded {result['usd']} USD, {approval}")
