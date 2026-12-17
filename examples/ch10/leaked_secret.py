"""Deleting a committed secret in a new commit leaves it in history (a fake key)."""

import tempfile
from pathlib import Path

from history_tools import build, git, show

with tempfile.TemporaryDirectory() as folder:
    repo = build(Path(folder))
    (repo / "notify.env").write_text("NOTIFY_API_KEY=ntf_live_EXAMPLE_ONLY_4f9c2a\n")
    git(repo, "add", "notify.env")
    git(
        repo,
        "commit",
        "-q",
        "-m",
        "Send approval emails",
        when="2027-04-20T09:00:00-06:00",
    )
    git(repo, "rm", "-q", "notify.env")
    git(repo, "commit", "-q", "-m", "Remove key file", when="2027-04-20T09:05:00-06:00")

    print(
        "Files in the latest version:",
        sorted(p.name for p in repo.iterdir() if p.is_file()),
    )
    show(repo, "show", "HEAD~1:notify.env")
