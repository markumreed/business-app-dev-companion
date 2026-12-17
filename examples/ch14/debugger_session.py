"""Step 5 with a debugger: stop v1.2.1 where it decides approval, and look
at what it compares.

The commands a person would type at the (Pdb) prompt are supplied as text, so the
session can be rerun exactly. Paths are printed relative to this folder.
"""

import contextlib
import io
import pdb
import tempfile
from pathlib import Path

import trace_import as setup  # reuses the preserved v1.2.1, its rates, and the two rows

HERE = Path(__file__).resolve().parent
# relative to this folder, where the script runs
module = "before/expense_app/nightly_import.py"
source = (HERE / module).read_text(encoding="utf-8").splitlines()
line = next(n for n, text in enumerate(source, 1) if "needs =" in text)
COMMANDS = [
    f"break {module}:{line}",
    "continue",
    "p ref",
    "p expense.total_paid, expense.currency",
    "p limit",
    "quit",
]

out = io.StringIO()
debugger = pdb.Pdb(
    stdin=io.StringIO("\n".join(COMMANDS) + "\n"), stdout=out, readrc=False
)
debugger.use_rawinput = False
with tempfile.TemporaryDirectory() as tmp:
    feed = Path(tmp) / "feed.csv"
    feed.write_text("\n".join([setup.FIELDS, setup.ROWS[0]]) + "\n", encoding="utf-8")
    con = setup.connect(Path(tmp) / "debug.db")
    setup.load_datasets(con, HERE.parents[1] / "datasets")
    policies = setup.load_policies(HERE / "policies")
    # "quit" ends the session by raising SystemExit
    with contextlib.suppress(SystemExit):
        debugger.runcall(setup.run_import, feed, con, policies, setup.PublishedRates())
transcript = out.getvalue().replace(str(HERE) + "/", "")
commands = iter(COMMANDS)
for chunk in transcript.split("(Pdb) ")[1:]:
    print(f"(Pdb) {next(commands, '')}")
    print(chunk.rstrip("\n")) if chunk.strip() else None
