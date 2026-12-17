"""Branches: branch, switch, merge, both kinds (Appendix C; fictional people).

A fast-forward merge moves main ahead to the branch. A merge of two branches that both
moved makes a merge commit with two parents.
"""

import tempfile
from pathlib import Path

from sandbox import Sandbox
from start import LIMITS, README, started

MEALS = "EP-7.4 meals per person per day,60.00,up to\n"


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        git = Sandbox(Path(folder))
        repo = started(git)

        git.show(repo, "switch", "-c", "readme-links")
        git.write(repo, "README.md", README + "\nThe policy is EP-7 (see Chapter 5).\n")
        git.at("2027-05-04T10:00:00-06:00")
        git.show(repo, "commit", "-q", "-am", "Name the policy in the README")
        git.show(repo, "switch", "main")
        git.show(repo, "merge", "readme-links")
        git.show(repo, "branch", "-d", "readme-links")

        git.show(repo, "switch", "-c", "meal-limit")
        git.write(repo, "limits.csv", LIMITS + MEALS)
        git.at("2027-05-04T11:00:00-06:00")
        git.show(repo, "commit", "-q", "-am", "Add the meal limit (EP-7.4)")
        git.show(repo, "switch", "main")
        git.write(repo, "README.md", README + "\nThe policy is EP-7 (Chapter 5).\n")
        git.at("2027-05-04T11:30:00-06:00")
        git.show(repo, "commit", "-q", "-am", "Shorten the README note")
        git.show(repo, "branch")
        git.at("2027-05-04T12:00:00-06:00")
        git.show(repo, "merge", "--no-edit", "meal-limit")
        git.show(repo, "log", "--oneline", "--graph")


if __name__ == "__main__":
    main()
