"""v1.7's operations as tests: migrations, a feed run twice, backups and restoring
them, and the settings a deployment must give (fictional case).

Oracles: issue #13 (each card transaction stored once); the runbook's recovery steps
(a backup counts only if it restores); config.py (forms only from the public address).
"""

import io
import signal
import sqlite3
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import ops_report
import pytest
from expense_app import accounts, admin, backup, migrations, serve
from expense_app.backup import BackupFailed, back_up, check, counts, restore
from expense_app.config import ConfigError, load_public_url
from expense_app.migrations import LATEST, migrate, schema_version
from expense_app.nightly_import import run_import
from expense_app.services import submit_expense
from expense_app.storage import connect, load_datasets, next_expense_id

HERE = Path(__file__).parent
DATASETS = HERE.parents[1] / "datasets"
NOON = datetime(2027, 7, 8, 18, 0, tzinfo=UTC)


def test_a_new_database_receives_every_migration(tmp_path):
    con = connect(tmp_path / "new.db")
    assert schema_version(con) == LATEST and migrate(con) == []


def test_a_v16_database_is_upgraded_and_keeps_its_lines(tmp_path):
    path = tmp_path / "v16.db"
    with closing(sqlite3.connect(path)) as con:  # as v1.6 left it: user_version 0
        con.executescript(migrations.SCHEMA.read_text(encoding="utf-8"))
    with closing(connect(path)) as con:  # connect() migrates
        load_datasets(con, DATASETS)
    with closing(sqlite3.connect(path)) as con:
        con.execute("PRAGMA user_version = 1")  # pretend v1.7 never ran
        con.execute("DROP INDEX requests_by_approver")
        con.execute("DROP TABLE card_transactions")
    with closing(sqlite3.connect(path)) as con:
        assert migrate(con) == [2, 3]
        assert con.execute("SELECT count(*) FROM expenses").fetchone()[0] == 200


def test_a_failing_migration_leaves_no_trace(db_path):
    broken = [*migrations.MIGRATIONS, (4, "broken", "CREATE TABLE t (x);\nNOT SQL;")]
    with closing(sqlite3.connect(db_path)) as con:
        with pytest.raises(sqlite3.OperationalError):
            migrate(con, broken)
        tables = {row[0] for row in con.execute("SELECT name FROM sqlite_schema")}
        assert schema_version(con) == LATEST and "t" not in tables


def test_running_the_same_feed_twice_imports_each_transaction_once(
    con, policy, published_rates
):
    feed = HERE / "card_feed_2027-05-12.csv"
    first, _ = run_import(feed, con, policy, published_rates)
    lines = con.execute("SELECT count(*) FROM expenses").fetchone()[0]
    second, _ = run_import(feed, con, policy, published_rates)
    assert con.execute("SELECT count(*) FROM expenses").fetchone()[0] == lines
    saved = [line.split()[2].rstrip(":") for line in first if " saved " in line]
    skipped = [line.split()[4].rstrip(":") for line in second]
    assert saved and skipped == saved
    assert all(line.endswith(": skipped") for line in second)


def test_a_backup_restores_what_was_there(db_path, tmp_path):
    folder = tmp_path / "backups"
    folder.mkdir()
    before = counts(db_path)
    copy = back_up(db_path, folder, NOON)
    assert copy.name == "expenses-20270708T1800Z.db" and check(copy) == []
    with closing(sqlite3.connect(db_path)) as con, con:  # a loss: every line removed
        con.execute("DELETE FROM expenses")
    restore(copy, db_path)
    assert counts(db_path) == before and check(db_path) == []


def test_a_damaged_backup_is_refused(db_path, tmp_path):
    folder = tmp_path / "backups"
    folder.mkdir()
    copy = back_up(db_path, folder, NOON)
    data = bytearray(copy.read_bytes())
    data[4096:8192] = b"\xff" * 4096  # one page of the copy overwritten
    copy.write_bytes(bytes(data))
    with pytest.raises(BackupFailed):
        restore(copy, db_path)
    assert counts(db_path)["lines"] == 200  # the database was left alone


def test_only_the_newest_backups_are_kept(db_path, tmp_path, monkeypatch):
    monkeypatch.setattr(backup, "KEEP", 3)
    folder = tmp_path / "backups"
    folder.mkdir()
    for hour in range(5):
        back_up(db_path, folder, NOON + timedelta(hours=hour))
    kept = sorted(path.name for path in folder.iterdir())
    assert kept == [f"expenses-20270708T{h}00Z.db" for h in (20, 21, 22)]


@pytest.mark.parametrize(
    "url, accepted",
    [
        ("https://expenses.kestrelridge.example", True),
        ("http://localhost:8080", True),  # a developer's machine
        ("http://expenses.kestrelridge.example", False),  # cookies would never arrive
        ("", False),
    ],
)
def test_forms_are_accepted_only_from_an_https_address(url, accepted):
    if accepted:
        assert load_public_url({"EXPENSE_PUBLIC_URL": url}) == url
    else:
        with pytest.raises(ConfigError):
            load_public_url({"EXPENSE_PUBLIC_URL": url})


def test_ids_keep_counting_past_9999(con):
    """Found by the company-scale database (June 30): as text, X-9999 sorted after
    X-10000, so v1.6 would have given X-10000 twice."""
    for number in (9999, 10000):
        con.execute(
            "INSERT INTO expenses VALUES (?, 'E-117', '2027-06-01', 'meals', 4200, 0,"
            " 0, 'USD', '', 1, 1, NULL)",
            (f"X-{number}",),
        )
    assert next_expense_id(con) == "X-10001"


def test_a_line_stored_during_the_bank_call_keeps_its_id(
    con, db_path, policy, published_rates
):
    """Issue #14: the ID was chosen before the bank was asked and stored after."""
    day, jun = date(2027, 5, 12), []

    class SlowBank:
        def rate_for(self, currency, on):  # Jun submits while Mei's line waits
            with closing(connect(db_path)) as other:
                jun.append(
                    submit_expense(other, policy, published_rates, "E-114", day,
                                   "lodging", Decimal("640.00"))
                )  # fmt: skip
            return published_rates.rate_for(currency, on)

    mei = submit_expense(con, policy, SlowBank(), "E-117", day, "lodging",
                         Decimal("510.00"), currency="EUR")  # fmt: skip
    assert (jun[0].expense.expense_id, mei.expense.expense_id) == ("X-1201", "X-1202")
    assert mei.request.expense_id == "X-1202"
    assert mei.request.request_id != jun[0].request.request_id


def test_people_submitting_at_once_all_get_their_own_ids(
    db_path, policy, published_rates
):
    """Issue #14, with the server's eight threads: 40 lines, none lost."""
    start = threading.Barrier(8)

    def five_lines(_):
        with closing(connect(db_path)) as con:
            start.wait()
            return [submit_expense(con, policy, published_rates, "E-117",
                                   date(2027, 6, 1), "lodging", Decimal("640.00"))
                    for _ in range(5)]  # fmt: skip

    with ThreadPoolExecutor(8) as pool:
        stored = [s for five in pool.map(five_lines, range(8)) for s in five]
    assert len({s.expense.expense_id for s in stored}) == 40
    assert len({s.request.request_id for s in stored}) == 40


def test_the_operator_loads_people_and_sets_a_password_from_standard_input(
    tmp_path, monkeypatch, capsys
):
    env = {"EXPENSE_DB": str(tmp_path / "pilot.db")}
    employees = (DATASETS / "employees.csv").read_text(encoding="utf-8")
    monkeypatch.setattr("sys.stdin", io.StringIO(employees))
    assert admin.main(["load-employees", "-"], env) == 0
    monkeypatch.setattr("sys.stdin", io.StringIO("too short\n"))
    assert admin.main(["set-password", "E-117"], env) == 1
    monkeypatch.setattr("sys.stdin", io.StringIO("mei-pilot-2027\n"))
    assert admin.main(["set-password", "E-117"], env) == 0
    assert capsys.readouterr().out.splitlines() == [
        "loaded 30 employees",
        "password set for E-117; any sessions it had are ended",
    ]
    with closing(connect(env["EXPENSE_DB"])) as con:
        assert accounts.sign_in(con, "E-117", "mei-pilot-2027", NOON) is not None
    assert admin.main(["set-password", "E-117", "mei-pilot-2027"], env) == 2


def test_the_server_refuses_to_start_without_its_settings(caplog):
    settings = {"EXPENSE_DB": "x.db", "EXPENSE_POLICY": str(HERE / "policies"),
                "BANK_RATES_URL": "https://rates.example", "BANK_RATES_API_KEY": "k",
                "EXPENSE_PUBLIC_URL": "http://kestrelridge.example"}  # fmt: skip
    assert serve.main(settings) == 3
    assert caplog.messages == [
        "not started: EXPENSE_PUBLIC_URL must be the https:// address people use"
    ]


def test_the_server_stops_at_once_when_asked(tmp_path, monkeypatch):
    """The restore drill (July 8): as PID 1 in a container, the server ignored SIGTERM,
    so `docker stop` waited ten seconds and then killed it."""
    seen = {}
    monkeypatch.setattr(serve, "serve", lambda app, **options: seen.update(
        options, handler=signal.getsignal(signal.SIGTERM)))  # fmt: skip
    monkeypatch.setattr(signal, "signal", lambda number, handler: seen.update(
        number=number, installed=handler))  # fmt: skip
    settings = {"EXPENSE_DB": str(tmp_path / "x.db"), "BANK_RATES_API_KEY": "k",
                "EXPENSE_POLICY": str(HERE / "policies"), "BANK_RATES_URL": "http://b",
                "EXPENSE_PUBLIC_URL": "http://localhost:8080"}  # fmt: skip
    assert serve.main(settings) == 0
    assert seen["number"] == signal.SIGTERM and seen["port"] == 8080
    with pytest.raises(SystemExit):
        seen["installed"](signal.SIGTERM, None)


def test_the_log_summary_counts_traffic_errors_and_latency():
    log = """2027-07-06 15:00:00,236 expense_app.serve version 1.7.1, database schema 3
2027-07-06 15:00:00,416 expense_app.requests GET /health 200 1 ms
2027-07-06 15:00:00,634 expense_app.requests POST /sign-in 303 198 ms
2027-07-06 15:00:00,648 expense_app.requests POST /expenses 503 5 ms
2027-07-06 15:00:00,858 expense_app.requests POST /requests/R-0001 200 7 ms
"""
    assert ops_report.summary(log.splitlines()) == [
        "traffic:  4 requests",
        "errors:   1 answered 5xx; 1 x 503 /expenses",
        # 95th percentile of 1, 5, 7, 198: 7 + 0.85 x (198 - 7) = 169.35
        "latency:  median 6 ms, 95th percentile 169 ms, slowest 198 ms",
    ]
