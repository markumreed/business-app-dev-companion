"""v1.7: backups of the expense database, and restoring one (fictional case).

    python -m expense_app.backup                  (hourly, from the server's scheduler)
    python -m expense_app.backup restore FILE     (only with the application stopped)

Settings: EXPENSE_DB and EXPENSE_BACKUP_DIR, a folder on a different disk. A backup
uses SQLite's online backup (sqlite3's Connection.backup), which makes a consistent
copy even while people are saving lines; copying the file could catch a write halfway.
A backup counts only after it passes SQLite's integrity check at the expected schema.
"""

import logging
import os
import sqlite3
import sys
from collections.abc import Mapping
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from .migrations import LATEST, schema_version

KEEP = 72  # three days of hourly backups
log = logging.getLogger("expense_app.backup")


class BackupFailed(RuntimeError):
    pass


def check(path: Path) -> list[str]:
    """What is wrong with a database file, if anything."""
    try:
        with closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True)) as con:
            result = con.execute("PRAGMA integrity_check").fetchone()[0]
            version = schema_version(con)
    except sqlite3.Error as error:
        return [f"unreadable: {error}"]
    problems = [] if result == "ok" else [f"integrity check: {result}"]
    if version != LATEST:
        problems.append(f"schema {version}, expected {LATEST}")
    return problems


def counts(path: Path) -> dict[str, int]:
    """How many lines, requests, and recorded decisions a database holds."""
    with closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True)) as con:
        found = con.execute(
            "SELECT (SELECT count(*) FROM expenses), "
            "(SELECT count(*) FROM approval_requests), (SELECT count(*) FROM audit_log)"
        ).fetchone()
    return dict(zip(("lines", "requests", "decisions"), found, strict=True))


def back_up(database: Path, folder: Path, now: datetime) -> Path:
    target = folder / f"expenses-{now:%Y%m%dT%H%MZ}.db"
    source = sqlite3.connect(f"file:{database}?mode=ro", uri=True)
    with closing(source), closing(sqlite3.connect(target)) as copy:
        source.backup(copy)
        copy.execute("PRAGMA journal_mode = DELETE")  # one file, nothing beside it
    if problems := check(target):
        target.unlink()
        raise BackupFailed(f"{target.name}: {'; '.join(problems)}")
    for old in sorted(folder.glob("expenses-*.db"))[:-KEEP]:
        old.unlink()
    return target


def restore(backup: Path, database: Path) -> None:
    """Replace the database with a backup. Only with the application stopped."""
    if problems := check(backup):
        raise BackupFailed(f"{backup.name}: {'; '.join(problems)}")
    source = sqlite3.connect(f"file:{backup}?mode=ro", uri=True)
    with closing(source), closing(sqlite3.connect(database)) as live:
        source.backup(live)


def main(argv: list[str], env: Mapping[str, str] = os.environ) -> int:
    logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(message)s")
    database, folder = env.get("EXPENSE_DB"), env.get("EXPENSE_BACKUP_DIR")
    if not (database and folder):
        log.error("EXPENSE_DB and EXPENSE_BACKUP_DIR are required")
        return 3
    try:
        if argv[:1] == ["restore"] and len(argv) == 2:
            restore(Path(argv[1]), Path(database))
            log.info("restored %s: %s", Path(argv[1]).name, counts(Path(database)))
            return 0
        target = back_up(Path(database), Path(folder), datetime.now(UTC))
    except (BackupFailed, sqlite3.Error) as error:
        log.error("failed: %s", error)
        return 1
    log.info("backed up to %s: %s", target.name, counts(target))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
