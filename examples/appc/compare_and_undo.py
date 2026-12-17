"""Compare, undo, and read history: diff, restore, revert, log, show (Appendix C;
fictional people).

Kofi catches a mistyped limit before committing it. Theo commits an unapproved change
to the receipt limit; Kofi undoes it with a new commit, so the history keeps both, and
the log answers who changed the limit and when.
"""

import tempfile
from pathlib import Path

from sandbox import Sandbox
from start import LIMITS, started

RAISE = "Raise the receipt limit to 100.00"


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        git = Sandbox(Path(folder))
        repo = started(git)

        git.write(repo, "limits.csv", LIMITS.replace("75.00", "7.50"))
        git.show(repo, "diff")
        git.show(repo, "restore", "limits.csv")
        git.show(repo, "status", "--short")

        git.write(repo, "limits.csv", LIMITS.replace("75.00", "100.00"))
        git.show(repo, "add", "limits.csv")
        git.show(repo, "restore", "--staged", "limits.csv")
        git.show(repo, "status", "--short")

        git.at("2027-05-03T11:30:00-06:00")
        git.show(repo, "commit", "-q", "-am", RAISE, who="theo")
        git.at("2027-05-03T14:05:00-06:00")
        git.show(repo, "revert", "--no-edit", "HEAD")
        git.show(repo, "log", "--format=%h %ad %an: %s", "--date=short")
        git.show(repo, "log", "--oneline", "-S100.00")
        git.show(repo, "show", "--stat")


if __name__ == "__main__":
    main()
