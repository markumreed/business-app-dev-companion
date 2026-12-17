"""The change routine, end to end (Chapter 9): `list --since`, the accepted way.

Builds a throwaway Git repository holding v0.6 as it was before the change, then
makes the change and runs the real checks: the diff, Ruff, pytest, and a commit.
Names and dates are fixed, so every run prints the same commit ID. pytest's timing
is left off its summary line; everything else is printed as the tools print it.
"""

import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
BOOK = HERE.parents[1]
FILES = [
    "README.md",
    "conftest.py",
    "csv_io.py",
    "expense_cli.py",
    "expense_db.py",
    "expense_model.py",
    "policy.json",
    "policy_source.py",
    "schema.sql",
    "test_cli.py",
    "test_policy_failure.py",
]
# The change: three pieces of expense_cli.py, one test, and the README's example.
ARGUMENT = """    listing.add_argument(
        "--since", type=iso_date, help="only lines on or after this date"
    )
"""
FILTER = """        if args.since and line.expense_date < args.since:
            continue
"""
TEST = """

def test_list_since_shows_only_recent_lines(db: Path, capsys) -> None:
    run(db, "submit", *HOTEL)
    capsys.readouterr()
    assert run(db, "list", "--employee", "E-114", "--since", "2027-04-01") == 0
    lines = capsys.readouterr().out.splitlines()
    assert [text.split()[0] for text in lines[1:]] == ["X-1201"]
"""
EXAMPLE = " --since 2027-04-01"


def before_the_change(name: str, text: str) -> str:
    """The file as it was before `--since`: today's file with the change taken out."""
    removals = {
        "expense_cli.py": [ARGUMENT, FILTER, EXAMPLE],
        "test_cli.py": [TEST],
        "README.md": [EXAMPLE],
    }.get(name, [])
    for piece in removals:
        assert text.count(piece) == 1, f"{name} no longer matches the change"
        text = text.replace(piece, "")
    return text


def run(repo: Path, command: str, show: bool = True) -> str:
    """Run a command as it would be typed in the repository; print it and its output."""
    words = shlex.split(command)
    tools = {"python": [sys.executable], "ruff": [sys.executable, "-m", "ruff"]}
    program = tools.get(words[0], words[:1]) + words[1:]
    when = "2027-04-14T15:20:00-06:00"
    team = ("Kestrel Ridge expense team", "expense-team@kestrelridge.example")
    env = {
        **os.environ,
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "LC_ALL": "C",
        "GIT_AUTHOR_NAME": team[0],
        "GIT_AUTHOR_EMAIL": team[1],
        "GIT_COMMITTER_NAME": team[0],
        "GIT_COMMITTER_EMAIL": team[1],
        "GIT_AUTHOR_DATE": when,
        "GIT_COMMITTER_DATE": when,
    }
    result = subprocess.run(program, cwd=repo, env=env, capture_output=True, text=True)
    output = result.stdout + result.stderr
    if show:
        print(f"$ {command}")
        print(re.sub(r" in [\d.]+s$", "", output, flags=re.M), end="")
    return output


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        # The same layout as the book: the datasets and ruff.toml two levels up.
        top = Path(folder)
        shutil.copytree(BOOK / "datasets", top / "datasets")
        shutil.copy(BOOK / "ruff.toml", top / "ruff.toml")
        repo = top / "examples" / "expense"
        repo.mkdir(parents=True)
        for name in FILES:
            text = (HERE / name).read_text(encoding="utf-8")
            (repo / name).write_text(before_the_change(name, text), encoding="utf-8")
        run(repo, "git init -q -b main", show=False)
        run(repo, "git add .", show=False)
        run(repo, 'git commit -q -m "Expense tool v0.6"', show=False)

        for name in FILES:  # the change, made and reviewed (steps Plan to Inspect)
            shutil.copy(HERE / name, repo / name)
        run(repo, "git diff")
        run(repo, "ruff check .")
        run(repo, "ruff format --check .")
        run(repo, "python -m pytest -q")
        run(repo, 'git commit -am "List lines since a date (FR-3, T6)"')


if __name__ == "__main__":
    main()
