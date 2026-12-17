"""Commit, push, fetch, pull: where each change is and who can see it (fictional)."""

import tempfile
from pathlib import Path

from history_tools import git, put


def status(label: str, repo: Path) -> None:
    print(f"{label:<30}{git(repo, 'status', '--short', '--branch').splitlines()[0]}")


def says(label: str, repo: Path) -> None:
    code = (repo / "expense_model.py").read_text(encoding="utf-8")
    rule = (
        "total_paid"
        if "expense.total_paid >= self.approval_limit" in code
        else "amount"
    )
    print(f"{label:<30}rule 7.2 compares expense.{rule}")


with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    # the shared repository
    git(root, "init", "-q", "--bare", "-b", "main", "origin.git")
    team = root / "team"
    git(root, "clone", "-q", "origin.git", "team")
    put(team, "v07_expense_model.py", "expense_model.py")
    git(team, "add", ".")
    git(team, "commit", "-q", "-m", "Add screening rules")
    git(team, "push", "-q", "origin", "main")
    git(root, "clone", "-q", "origin.git", "marcus")  # Marcus's copy
    marcus = root / "marcus"

    put(team, "v08_expense_model.py", "expense_model.py")
    git(team, "commit", "-q", "-am", "Tidy up policy checks", who="theo")
    print("After Theo commits (not pushed):")
    status("  Theo's copy", team)
    git(marcus, "fetch", "-q")
    status("  Marcus's copy, after fetch", marcus)

    git(team, "push", "-q", "origin", "main")
    print("After Theo pushes:")
    status("  Theo's copy", team)
    git(marcus, "fetch", "-q")
    status("  Marcus's copy, after fetch", marcus)
    says("  Marcus's files say", marcus)
    git(marcus, "pull", "-q", "--ff-only")
    status("  Marcus's copy, after pull", marcus)
    says("  Marcus's files now say", marcus)
