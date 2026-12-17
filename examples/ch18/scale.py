"""A company-scale database for measuring v1.7 (fictional case; synthetic data).

What if every one of Kestrel Ridge's 420 employees used the application for three
years? This writes that many people and lines, seeded so every run is the same: six
lines a month each, about one in seven of them $500.00 or more, each with an
approval request, decided except in the last month. Names are made up and numbered.
"""

import random
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

from expense_app.storage import connect

CATEGORIES = ("lodging", "meals", "airfare", "ground_transport", "supplies")
FIRST, DAYS = date(2024, 7, 1), 3 * 365
VERSION = "EP-7 rev. 2027-04-30"


def build(path: Path, people: int = 420, seed: int = 2027) -> dict[str, int]:
    rng = random.Random(seed)
    managers = [f"E-{n}" for n in range(101, 141)]  # forty managers, ten each
    employees = [
        (f"E-{n}", f"Person {n}", "manager" if n < 141 else "employee",
         None if n < 141 else managers[(n - 141) % 40], "Synthetic")
        for n in range(101, 101 + people)
    ]  # fmt: skip
    lines, requests = [], []
    for employee_id, _, _, manager_id, _ in employees:
        for _ in range(6 * 36):
            spent = FIRST + timedelta(days=rng.randrange(DAYS))
            big = rng.random() < 0.15
            cents = (
                rng.randrange(50_000, 150_000) if big else rng.randrange(1_000, 50_000)
            )
            expense_id = f"X-{1001 + len(lines)}"
            lines.append((expense_id, employee_id, spent.isoformat(),
                          rng.choice(CATEGORIES), cents, 0, 0, "USD", "", 1, 1,
                          (spent + timedelta(days=2)).isoformat()))  # fmt: skip
            if cents >= 50_000:
                approver = manager_id or "E-101"
                recent = spent >= FIRST + timedelta(days=DAYS - 30)
                status = "pending" if recent else "approved"
                decided = None if recent else (spent + timedelta(days=4)).isoformat()
                requests.append((f"R-{len(requests) + 1:04d}", expense_id, approver,
                                 VERSION, status, decided, ""))  # fmt: skip
    with closing(connect(path)) as con, con:
        con.executemany("INSERT INTO employees VALUES (?, ?, ?, ?, ?)", employees)
        con.executemany(
            "INSERT INTO expenses VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", lines
        )
        con.executemany(
            "INSERT INTO approval_requests VALUES (?, ?, ?, ?, ?, ?, ?)", requests
        )
    return {"people": len(employees), "lines": len(lines), "requests": len(requests)}


def without_index(path: Path) -> None:
    """The same database as v1.7.0 had it: without migration 3's index."""
    with closing(sqlite3.connect(path)) as con:
        con.execute("DROP INDEX requests_by_approver")
