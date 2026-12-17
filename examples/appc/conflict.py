"""Troubleshooting: a rejected push, a pull that needs a choice, and a merge conflict
(Appendix C; fictional people).

Theo and Kofi both change the receipt rule's wording. Theo pushes first.
"""

import tempfile
from pathlib import Path

from sandbox import Sandbox
from start import LIMITS, started

URL = "https://github.com/ORGANIZATION/practice.git"
THEIRS = LIMITS.replace("75.00,over", "75.00,over (not at)")
OURS = LIMITS.replace("75.00,over", "75.00,strictly over")
RESOLVED = LIMITS.replace("75.00,over", "75.00,strictly over (75.00 needs none)")


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        git = Sandbox(Path(folder))
        kofi = started(git)
        git.quiet(git.root / "github", "init", "-q", "--bare", "practice.git")
        git.quiet(kofi, "remote", "add", "origin", URL)
        git.quiet(kofi, "push", "-q", "-u", "origin", "main")
        (git.root / "theo").mkdir()
        git.quiet(git.root / "theo", "clone", "-q", URL, who="theo")
        theo = git.root / "theo" / "practice"

        git.at("2027-05-06T10:00:00-06:00")
        git.write(theo, "limits.csv", THEIRS)
        git.quiet(theo, "commit", "-q", "-am", "Spell out the receipt rule", who="theo")
        git.quiet(theo, "push", "-q", who="theo")

        git.at("2027-05-06T10:20:00-06:00")
        git.write(kofi, "limits.csv", OURS)
        git.show(kofi, "commit", "-q", "-am", "Say the receipt boundary is strict (A4)")
        git.show(kofi, "push", ok=False)
        git.show(kofi, "pull", ok=False)
        git.show(kofi, "pull", "--no-rebase", ok=False)
        print("$ cat limits.csv")
        print((kofi / "limits.csv").read_text(encoding="utf-8"), end="")

        git.write(kofi, "limits.csv", RESOLVED)
        git.at("2027-05-06T10:40:00-06:00")
        git.show(kofi, "add", "limits.csv")
        git.show(kofi, "commit", "-q", "-m", "Merge the receipt wording (A4)")
        git.show(kofi, "push", "-q")
        git.show(kofi, "log", "--oneline", "--graph")


if __name__ == "__main__":
    main()
