"""Start a repository: init, status, add, commit, log (Appendix C; fictional people).

Kofi starts a practice repository with the expense policy's limits and a README. The
.env file stands in for a file holding a key: .gitignore keeps Git from tracking it.
"""

import tempfile
from pathlib import Path

from sandbox import Sandbox

LIMITS = (
    "rule,limit,boundary\nEP-7.2 approval,500.00,or more\nEP-7.3 receipt,75.00,over\n"
)
README = "# Practice repository\n\nPolicy limits, for practicing Git commands.\n"
FILES = {
    "limits.csv": LIMITS,
    "README.md": README,
    ".gitignore": ".env\n",
    ".env": "RATES_KEY=not-a-real-key\n",
}
MESSAGE = "Add the policy limits and a README"


def started(git: Sandbox, shown: bool = False) -> Path:
    """The repository after its first commit; with shown=True, print each step."""
    run = git.show if shown else git.quiet
    repo = git.root / "practice"
    repo.mkdir()
    run(repo, "init")
    for name, text in FILES.items():
        git.write(repo, name, text)
    if shown:
        git.show(repo, "status")
    run(repo, "add", ".gitignore", "README.md", "limits.csv")
    if shown:
        git.show(repo, "status", "--short")
    run(repo, "commit", "-m", MESSAGE)
    if shown:
        git.show(repo, "log")
    return repo


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        started(Sandbox(Path(folder)), shown=True)


if __name__ == "__main__":
    main()
