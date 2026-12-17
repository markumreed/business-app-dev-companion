"""The screening report's history as of April 16 (fictional people and data)."""

import tempfile
from pathlib import Path

from history_tools import build, show

with tempfile.TemporaryDirectory() as folder:
    repo = build(Path(folder))
    show(repo, "log", "--format=%h  %ad  %an  %s%d", "--date=format:%b %d %H:%M")
