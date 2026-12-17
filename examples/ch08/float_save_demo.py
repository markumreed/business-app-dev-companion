"""Save line X-1042 with each routine, reopen it, ask the policy again (fictional)."""

import tempfile
from pathlib import Path

import json_store
import json_store_ai
from expense_model import ExpensePolicy
from sample_lines import HOTEL as hotel

policy = ExpensePolicy(version="EP-7 rev. 2027-03-22")
print(
    f"Before saving:     total {hotel.total_paid}, approval "
    f"{policy.requires_approval(hotel)}"
)

with tempfile.TemporaryDirectory() as folder:
    for label, store in (("AI routine", json_store_ai), ("Corrected", json_store)):
        path = Path(folder) / "expenses.json"
        store.save(path, [hotel])
        stored = path.read_text(encoding="utf-8")
        amount = stored[stored.index('"amount"') :].split(",")[0]
        line = store.load(path)[0]
        print(
            f"{label + ':':<18} file has {amount}; screen shows {line.total_paid:.2f}, "
            f"approval {policy.requires_approval(line)}"
        )
        print(f"{'':<18} actual total {line.total_paid}")
