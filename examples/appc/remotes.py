"""Remotes: remote, push, clone, fetch, pull (Appendix C; fictional people).

Kofi publishes the practice repository; Theo clones it and pushes a change; Kofi
brings it in. Each person works in a folder of their own; the folder that stands in
for GitHub is <temporary folder>/github.
"""

import tempfile
from pathlib import Path

from sandbox import ADDRESS, Sandbox
from start import README, started

URL = f"{ADDRESS}practice.git"


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        git = Sandbox(Path(folder))
        kofi = started(git)
        git.quiet(git.root / "github", "init", "-q", "--bare", "practice.git")

        git.show(kofi, "remote", "add", "origin", URL)
        git.show(kofi, "remote")
        git.show(kofi, "config", "--get", "remote.origin.url")
        git.show(kofi, "push", "-u", "origin", "main")
        git.show(kofi, "status")

        desk = git.root / "theo"
        desk.mkdir()
        git.show(desk, "clone", URL, who="theo")
        theo = desk / "practice"
        git.write(theo, "README.md", README + "\nAsk Renée before changing a limit.\n")
        git.at("2027-05-05T09:30:00-06:00")
        git.show(theo, "commit", "-q", "-am", "Say who owns the limits", who="theo")
        git.show(theo, "push", who="theo")

        git.show(kofi, "fetch")
        git.show(kofi, "status")
        git.show(kofi, "pull")
        git.show(kofi, "log", "--oneline")


if __name__ == "__main__":
    main()
