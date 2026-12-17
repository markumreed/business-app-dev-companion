"""Run a version's nightly import, in its own process, on a feed file or v2 rows."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = "card_ref,employee_id,date,category,charged,gratuity,currency,description"
NIGHT = HERE / "card_feed_2027-05-12.csv"


def run_night(version: str, feed: Path | list[str]) -> list[dict]:
    """One dict per report line; version is "before" (v1.2.1) or "." (v1.3)."""
    with tempfile.TemporaryDirectory() as tmp:
        if isinstance(feed, list):
            path = Path(tmp) / "feed.csv"
            path.write_text("\n".join([FIELDS, *feed]) + "\n", encoding="utf-8")
            feed = path
        command = [sys.executable, str(HERE / "night.py"), version, str(feed)]
        out = subprocess.run(command, capture_output=True, text=True, check=True).stdout
    return [json.loads(line) for line in out.splitlines()]


def feed_rows(feed: Path = NIGHT) -> list[str]:
    """The data lines of a feed file, without its header."""
    return feed.read_text(encoding="utf-8").splitlines()[1:]
