"""Build the screening report's repository with a fixed, repeatable
history (fictional people).

Every commit has a set author, committer, and time, and Git ignores the machine's own
settings, so the commit IDs come out the same on every run.
"""

import os
import shutil
import subprocess
from pathlib import Path

FILES = Path(__file__).parent / "history"
GLOBAL_CONFIG = os.devnull  # clone_demo.py points this at a file of its own
PEOPLE = {
    "kofi": ("Kofi Asante", "kofi.asante@kestrelridge.example"),
    "theo": ("Theo Brandt", "theo.brandt@kestrelridge.example"),
    "sam": ("Sam Whitfield", "sam.whitfield@kestrelridge.example"),
    "marcus": ("Marcus Lindqvist", "marcus.lindqvist@kestrelridge.example"),
}


def environment(who: str, when: str) -> dict[str, str]:
    """Git settings for one person at one moment, ignoring the machine's own."""
    name, email = PEOPLE[who]
    return {
        **os.environ,
        "GIT_CONFIG_GLOBAL": GLOBAL_CONFIG,
        "GIT_CONFIG_NOSYSTEM": "1",
        "LC_ALL": "C",
        "GIT_AUTHOR_NAME": name,
        "GIT_AUTHOR_EMAIL": email,
        "GIT_COMMITTER_NAME": name,
        "GIT_COMMITTER_EMAIL": email,
        "GIT_AUTHOR_DATE": when,
        "GIT_COMMITTER_DATE": when,
    }


def git(
    repo: Path, *args: str, who: str = "kofi", when: str = "2027-04-15T09:10:00-06:00"
) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        env=environment(who, when),
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


def attempt(
    repo: Path, *args: str, who: str = "kofi", when: str = "2027-04-15T09:10:00-06:00"
) -> tuple[int, str]:
    """Run a Git command that may fail, such as a merge with a conflict."""
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        env=environment(who, when),
        capture_output=True,
        text=True,
    )
    return result.returncode, result.stdout + result.stderr


def show(
    repo: Path, *args: str, who: str = "kofi", when: str = "2027-04-15T09:10:00-06:00"
) -> None:
    """Print a command the way it would be typed, then everything it printed."""
    shown = " ".join(f'"{a}"' if " " in a else a for a in args)
    print(f"$ git {shown}")
    code, output = attempt(repo, *args, who=who, when=when)
    print(output, end="")
    if code:
        raise SystemExit(f"git {shown} failed")


def put(repo: Path, source: str, target: str) -> None:
    shutil.copy(FILES / source, repo / target)


def build(folder: Path) -> Path:
    """The history up to tag v0.8, as it stood on the evening of April 16."""
    repo = folder / "screening"
    repo.mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    put(repo, "v07_expense_model.py", "expense_model.py")
    put(repo, "screen.py", "screen.py")
    put(repo, "lines.csv", "lines.csv")
    put(repo, "README_v07.md", "README.md")
    git(repo, "add", ".")
    git(
        repo,
        "commit",
        "-q",
        "-m",
        "Add screening report (FR-1, FR-4)",
    )
    git(repo, "tag", "v0.7")

    put(repo, "v08_expense_model.py", "expense_model.py")
    git(
        repo,
        "commit",
        "-q",
        "-am",
        "Tidy up policy checks",
        who="theo",
        when="2027-04-16T16:45:00-06:00",
    )
    put(repo, "README_v08.md", "README.md")
    git(
        repo,
        "commit",
        "-q",
        "-am",
        "Update README",
        who="theo",
        when="2027-04-16T17:02:00-06:00",
    )
    git(repo, "tag", "v0.8")
    return repo


def commit_of(repo: Path, message: str) -> str:
    return git(repo, "log", "--format=%h", f"--grep=^{message}$").strip()
