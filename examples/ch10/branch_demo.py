"""Two branches from v0.8.1, and the first one merged (April 20; fictional people).

Kofi adds the commit ID to the report header (NFR-3). Theo, at Marcus's request,
adds the name of the file screened. Both change the same line. The program plays
every person in one repository; in practice each works in a clone of the shared
repository and pushes the branch.
"""

import tempfile
from pathlib import Path

from history_tools import build, git, put, show
from revert_fix import fix

KOFI, THEO, SAM = (
    "2027-04-20T09:30:00-06:00",
    "2027-04-20T10:15:00-06:00",
    "2027-04-20T11:00:00-06:00",
)


def kofi_starts(repo: Path) -> None:
    git(repo, "switch", "-q", "-c", "report/commit-id", when=KOFI)
    put(repo, "screen_commit_id.py", "screen.py")
    put(repo, "check_report_code.py", "test_report_code.py")


def kofi_commits(repo: Path) -> None:
    message = "Report the commit ID in the header (NFR-3)"
    git(repo, "commit", "-q", "-m", message, when=KOFI)


def theo_branch(repo: Path) -> None:
    git(repo, "switch", "-q", "-c", "report/input-name", "main", who="theo", when=THEO)
    put(repo, "screen_input_name.py", "screen.py")
    put(repo, "check_report_input.py", "test_report_input.py")
    git(repo, "add", ".", who="theo", when=THEO)
    message = "Name the input file in the header"
    git(repo, "commit", "-q", "-m", message, who="theo", when=THEO)


def merge_args(number: int, branch: str) -> list[str]:
    """What GitHub runs when a reviewed pull request is merged (a merge commit)."""
    return [
        "merge",
        "--no-ff",
        branch,
        "-m",
        f"Merge pull request #{number} from {branch}",
    ]


def history_to_first_merge(folder: Path) -> Path:
    """v0.8.1, both branches, and pull request #3 merged, without printing."""
    repo = build(folder)
    fix(repo)
    kofi_starts(repo)
    git(repo, "add", ".", when=KOFI)
    kofi_commits(repo)
    theo_branch(repo)
    git(repo, "switch", "-q", "main", who="sam", when=SAM)
    git(repo, *merge_args(3, "report/commit-id"), who="sam", when=SAM)
    return repo


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        repo = build(Path(folder))
        fix(repo)
        kofi_starts(repo)
        show(repo, "status")
        show(repo, "add", ".", when=KOFI)
        show(repo, "status", "--short")
        kofi_commits(repo)
        theo_branch(repo)
        show(repo, "branch")
        git(repo, "switch", "-q", "main", who="sam", when=SAM)
        show(repo, *merge_args(3, "report/commit-id"), who="sam", when=SAM)


if __name__ == "__main__":
    main()
