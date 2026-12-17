"""History records what the committer says about authorship (fictional people)."""

import tempfile
from pathlib import Path

from history_tools import build, git, show

with tempfile.TemporaryDirectory() as folder:
    repo = build(Path(folder))
    (repo / "NOTES.md").write_text("Approved approach for rule 7.2.\n")
    git(repo, "add", "NOTES.md")
    git(
        repo,
        "commit",
        "-q",
        "-m",
        "Record the rule 7.2 approach",
        "--author=Renée Okafor <renee.okafor@kestrelridge.example>",
        when="2027-04-20T11:00:00-06:00",
    )
    show(repo, "log", "-1", "--format=author:    %an%ncommitter: %cn%nmessage:   %s")
