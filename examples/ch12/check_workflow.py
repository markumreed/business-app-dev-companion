"""actionlint on the checks workflow, and on a copy with three common mistakes
(fictional case). Each message is cut to its first sentence."""

import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

HERE = Path(__file__).parent
# actionlint-py (pinned) installs the program beside Python, or on uv's PATH
BESIDE_PYTHON = Path(sys.executable).parent / "actionlint"
ACTIONLINT = (
    str(BESIDE_PYTHON) if BESIDE_PYTHON.exists() else shutil.which("actionlint")
)
WORKFLOW = ".github/workflows/checks.yml"
MISTAKES = [
    ("  pull_request:\n", "  pull-request:\n"),
    ("timeout-minutes: 10", "timeout-minutes: ten"),
    (
        "        run: .venv/bin/ruff check .\n",
        "        run: .venv/bin/ruff check .\n        with:\n          fix: true\n",
    ),
]


def lint(folder: Path, name: str) -> list[str]:
    result = subprocess.run(
        [ACTIONLINT, "-oneline", name], cwd=folder, capture_output=True, text=True
    )
    if result.returncode == 0:
        return ["  no problems found"]
    lines = []
    for problem in result.stdout.splitlines():
        place, message = problem.removeprefix(f"{name}:").split(": ", 1)
        first = message.rsplit(" [", 1)[0].split(". ")[0].rstrip(".")
        text = f"  {place:<7}{first}"
        lines += textwrap.wrap(text, 88, subsequent_indent=" " * 9)
    return lines


print(f"actionlint {WORKFLOW}")
print("\n".join(lint(HERE, WORKFLOW)))
text = (HERE / WORKFLOW).read_text(encoding="utf-8")
for right, wrong in MISTAKES:
    text = text.replace(right, wrong)
with tempfile.TemporaryDirectory() as folder:
    (Path(folder) / "checks.yml").write_text(text, encoding="utf-8")
    print("actionlint on a copy with three mistakes (line:column, message)")
    print("\n".join(lint(Path(folder), "checks.yml")))
