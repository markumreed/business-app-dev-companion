"""Find the commit that introduced each defect with git bisect, in
a throwaway repository.

The repository is rebuilt from the five commits of the May 11 pull request (fictional):
v1.2, then the four changes that became v1.2.1. `git bisect run` runs check_commit.py
at each commit it chooses; the script exits 0 if the defect is absent (good) and 1 if
it is present (bad).
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
V12 = HERE.parent / "ch13" / "expense_app"  # v1.2, as merged May 10
V121 = HERE / "before" / "expense_app"  # v1.2.1, as merged May 11
FEED_V2 = """    money(row["charged"], "charged"),
                money("0.00"),
                money(row["gratuity"], "gratuity"),"""
FEED_V1 = """    money(row["amount"]),
                money(row["tax"]),
                money(row["tip"]),"""
# fixed, so every run builds the same history
WHO, WHEN = "Theo Brandt", "2027-05-11T10:00:00"
ENV = {
    **os.environ,
    "GIT_AUTHOR_NAME": WHO,
    "GIT_COMMITTER_NAME": WHO,
    "GIT_AUTHOR_EMAIL": "theo@kestrel.example",
    "GIT_COMMITTER_EMAIL": "theo@kestrel.example",
    "GIT_AUTHOR_DATE": WHEN,
    "GIT_COMMITTER_DATE": WHEN,
}


def git(repo: Path, *args: str) -> str:
    run = subprocess.run(
        ["git", *args], cwd=repo, env=ENV, capture_output=True, text=True
    )
    return run.stdout


def commit(repo: Path, message: str) -> None:
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


def edit(repo: Path, old: str, new: str) -> None:
    path = repo / "expense_app" / "nightly_import.py"
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, old
    path.write_text(text.replace(old, new), encoding="utf-8")


with tempfile.TemporaryDirectory() as tmp:
    repo = Path(tmp) / "expense-app"
    shutil.copytree(
        V12, repo / "expense_app", ignore=shutil.ignore_patterns("__pycache__")
    )
    git(repo, "init", "-q", "-b", "main")
    commit(repo, "v1.2: consolidated test suite")
    edit(repo, FEED_V1, FEED_V2)
    commit(repo, "Read the card provider's feed v2 (charged, gratuity)")
    edit(
        repo, "is held for tomorrow's run.", "is held for tomorrow's run and reported."
    )
    commit(repo, "Import: say in the docstring that held lines are reported")
    shutil.copy(V121 / "nightly_import.py", repo / "expense_app" / "nightly_import.py")
    commit(
        repo, "Batch import: decide every line, then one bank call per currency and day"
    )
    (repo / "feed_v2_example.csv").write_text((HERE / "card_feed.csv").read_text())
    commit(repo, "Add an example feed v2 file")

    for defect in ("D-1", "D-2"):
        log = Path(tmp) / f"{defect}.log"
        check = [sys.executable, str(HERE / "check_commit.py"), defect, str(log)]
        git(repo, "bisect", "start", "main", "main~4")  # bad, then good
        git(repo, "bisect", "run", *check)
        first_bad = git(repo, "log", "-1", "--format=%s", "refs/bisect/bad").strip()
        git(repo, "bisect", "reset")
        print(f"{defect}: commits tested")
        print(log.read_text(), end="")
        print(f"  first bad commit:\n       {first_bad}")
