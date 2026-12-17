"""What changed in the rules between v0.7 and v0.8? (fictional data)"""

import tempfile
from pathlib import Path

from history_tools import build, show

with tempfile.TemporaryDirectory() as folder:
    repo = build(Path(folder))
    show(repo, "diff", "v0.7", "v0.8", "--", "expense_model.py")
