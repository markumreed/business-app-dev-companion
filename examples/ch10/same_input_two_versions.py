"""Run the same screening input at v0.7 and at v0.8 (fictional data)."""

import subprocess
import sys
import tempfile
from pathlib import Path

from history_tools import build, git

with tempfile.TemporaryDirectory() as folder:
    repo = build(Path(folder))
    for tag in ("v0.7", "v0.8"):
        # the files exactly as they were at the tag
        git(repo, "switch", "--quiet", "--detach", tag)
        print(f"$ git switch --detach {tag} && python screen.py lines.csv")
        run = [sys.executable, "screen.py", "lines.csv"]
        print(
            subprocess.run(
                run, cwd=repo, capture_output=True, text=True, check=True
            ).stdout,
            end="",
        )
