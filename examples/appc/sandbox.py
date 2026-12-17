"""Run Git with fixed people and times, so every run prints the same output
(Appendix C; fictional people).

Each example builds a practice repository in a temporary folder. Git's own settings
on the machine are ignored. A setting (url.<base>.insteadOf) makes the GitHub address
read from a local folder, so the remote examples need no network or account. Output
shows that folder's changing name as <temporary folder>.
"""

import os
import subprocess
from pathlib import Path

ADDRESS = "https://github.com/ORGANIZATION/"
PEOPLE = {
    "kofi": ("Kofi Asante", "kofi.asante@kestrelridge.example"),
    "theo": ("Theo Brandt", "theo.brandt@kestrelridge.example"),
}


class Sandbox:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.config = root / "gitconfig"
        (root / "github").mkdir()
        self.config.write_text(
            f'[url "{root / "github"}/"]\n\tinsteadOf = {ADDRESS}\n'
            "[init]\n\tdefaultBranch = main\n"
            "[advice]\n\tdefaultBranchName = false\n",
            encoding="utf-8",
        )
        self.when = "2027-05-03T09:00:00-06:00"

    def environment(self, who: str) -> dict[str, str]:
        name, email = PEOPLE[who]
        return {
            **os.environ,
            "GIT_CONFIG_GLOBAL": str(self.config),
            "GIT_CONFIG_NOSYSTEM": "1",
            "LC_ALL": "C",
            "GIT_AUTHOR_NAME": name,
            "GIT_AUTHOR_EMAIL": email,
            "GIT_COMMITTER_NAME": name,
            "GIT_COMMITTER_EMAIL": email,
            "GIT_AUTHOR_DATE": self.when,
            "GIT_COMMITTER_DATE": self.when,
            "GIT_EDITOR": "true",
            "GIT_PAGER": "cat",
        }

    def run(self, repo: Path, *args: str, who: str = "kofi") -> tuple[int, str]:
        result = subprocess.run(
            ["git", *args],
            cwd=repo,
            env=self.environment(who),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,  # one stream, in the order Git wrote it
            text=True,
        )
        return result.returncode, result.stdout

    def quiet(self, repo: Path, *args: str, who: str = "kofi") -> str:
        code, output = self.run(repo, *args, who=who)
        if code:
            raise SystemExit(f"git {' '.join(args)} failed:\n{output}")
        return output

    def show(self, repo: Path, *args: str, who: str = "kofi", ok: bool = True) -> None:
        """Print the command as typed, then everything Git printed, with the
        temporary folder's name replaced and spaces at the ends of lines trimmed."""
        typed = " ".join(f'"{a}"' if " " in a else a for a in args)
        print(f"$ git {typed}")
        code, output = self.run(repo, *args, who=who)
        for line in output.splitlines():
            print(line.replace(str(self.root), "<temporary folder>").rstrip())
        if ok and code:
            raise SystemExit(f"git {typed} failed")

    def write(self, repo: Path, name: str, text: str) -> None:
        (repo / name).write_text(text, encoding="utf-8")

    def at(self, when: str) -> None:
        """Move the clock: later commits get this date."""
        self.when = when
