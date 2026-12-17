"""Is v1.7 fast enough? Measurements in a company-scale database (fictional case;
synthetic data from scale.py). The times depend on the machine: compare them with
each other, not with another machine's. The memory check reads /proc, so it runs
on Linux only.
"""

import cProfile
import io
import pstats
import sqlite3
import subprocess
import sys
import tempfile
import timeit
import tracemalloc
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from wsgiref.util import setup_testing_defaults

from expense_app import accounts
from expense_app.csv_io import duplicates
from expense_app.policy_source import load_policies
from expense_app.storage import connect, next_expense_id, waiting_for
from expense_app.web_app import create_app
from scale import build, without_index

HERE = Path(__file__).parent
URL = "https://expenses.kestrelridge.example"
NOW = datetime(2027, 6, 30, 15, 0, tzinfo=UTC)


def best_ms(action, number: int = 100, repeat: int = 5) -> float:
    """The fastest of several runs, per call: the least disturbed by other work."""
    return min(timeit.repeat(action, number=number, repeat=repeat)) / number * 1000


def visit(app) -> None:
    """An approver signs in, opens her waiting requests, and opens the first one."""

    def call(method, path, form=None, cookie=""):
        body = urlencode(form or {}).encode()
        environ = {"REQUEST_METHOD": method, "PATH_INFO": path, "HTTP_COOKIE": cookie,
                   "CONTENT_LENGTH": str(len(body)), "wsgi.input": io.BytesIO(body),
                   "HTTP_SEC_FETCH_SITE": "same-origin"}  # fmt: skip
        setup_testing_defaults(environ)
        answer = {}
        page = app(environ, lambda status, headers: answer.update(headers))
        return answer, b"".join(page).decode()

    headers, _ = call("POST", "/sign-in", {"employee_id": "E-103", "password": "pw"})
    cookie = dict(headers)["Set-Cookie"].split(";")[0] if headers else ""
    _, queue = call("GET", "/requests", cookie=cookie)
    first = queue.split('href="')[1].split('"')[0]
    call("GET", first, cookie=cookie)


def peak_mib(code: str) -> float:
    """The peak memory (VmHWM) of a new Python process that runs `code`."""
    script = f"import hashlib\n{code}\nprint(open('/proc/self/status').read())"
    found = subprocess.run([sys.executable, "-c", script], capture_output=True)
    [line] = [x for x in found.stdout.decode().splitlines() if x.startswith("VmHWM")]
    return int(line.split()[1]) / 1024  # the line reads "VmHWM:  12345 kB"


def text_max(con: sqlite3.Connection) -> str:  # v1.6's query, for comparison
    return con.execute("SELECT MAX(expense_id) FROM expenses").fetchone()[0]


def duplicates_in_lists(rows: list[dict[str, str]]) -> list[str]:
    """The same check with lists instead of dictionaries."""
    found, ids, facts = [], [], []
    for row in rows:
        same = (row["employee_id"], row["expense_date"], row["amount"])
        if row["expense_id"] in ids:
            found.append(f"{row['expense_id']}: expense_id used twice")
        if same in facts:
            found.append(f"{row['expense_id']}: same employee, date, and amount")
        ids.append(row["expense_id"])
        facts.append(same)
    return found


with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "company.db"
    build(path)
    with closing(connect(path)) as con:
        accounts.set_password(con, "E-103", "pw")
        indexed = best_ms(lambda: waiting_for(con, "E-103"))
        numeric = best_ms(lambda: next_expense_id(con), 20)
        text = best_ms(lambda: text_max(con), 20)
        sign_in = best_ms(lambda: accounts.sign_in(con, "E-103", "pw", NOW), 3)
    without_index(path)
    with closing(connect(path)) as con:
        scanned = best_ms(lambda: waiting_for(con, "E-103"))
    print(f"Waiting requests: {scanned:.2f} ms scanning, {indexed:.3f} ms with index")
    print(f"Next line ID: {numeric:.2f} ms as numbers ({text:.3f} ms as text, wrong)")
    print(f"One sign-in (scrypt, on purpose): {sign_in:.0f} ms")

    app = create_app(path, load_policies(HERE / "policies"), None, URL, lambda: NOW)
    profile = cProfile.Profile()
    profile.runcall(visit, app)
    out = io.StringIO()
    pstats.Stats(profile, stream=out).sort_stats("tottime").print_stats(4)
    total = pstats.Stats(profile).total_tt * 1000
    print(f"Profile of one approver's visit ({total:.0f} ms), most time first:")
    for row in out.getvalue().splitlines():
        parts = row.split(maxsplit=5)
        if len(parts) == 6 and parts[1].replace(".", "").isdigit():
            where = parts[5].rsplit("/", 1)[-1]  # the file's name, not its folder
            print(f"  {float(parts[1]) * 1000:6.0f} ms  {parts[0]:>5} calls  {where}")

    tracemalloc.start()
    visit(app)
    peak = tracemalloc.get_traced_memory()[1] / 1024
    tracemalloc.stop()
    print(f"Python's own allocations during one visit: {peak:,.0f} KiB at most")

scrypt = "hashlib.scrypt(b'pw', salt=bytes(16), n=2**17, r=8, p=1, maxmem=2**28)"
print(f"A new process: {peak_mib(''):.0f} MiB; after one sign-in's scrypt: "
      f"{peak_mib(scrypt):.0f} MiB")  # fmt: skip

for size in (2_500, 25_000):
    rows = [{"expense_id": f"X-{n}", "employee_id": f"E-{100 + n % 420}",
             "expense_date": "2027-06-30", "category": "meals", "amount": str(n),
             "tax": "0.00"} for n in range(size)]  # fmt: skip
    dicts = best_ms(lambda rows=rows: duplicates(rows), 1)
    lists = best_ms(lambda rows=rows: duplicates_in_lists(rows), 1, 2)
    print(f"Duplicate check, {size:,} rows: {dicts:.1f} ms with dicts, "
          f"{lists:,.0f} ms with lists")  # fmt: skip
