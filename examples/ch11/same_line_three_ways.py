"""v1.0: one CAD hotel line through all three interfaces, each with a fresh database."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from expense_app.nightly_import import run_import
from expense_app.policy_source import load_policy
from expense_app.rates import BankRateClient
from expense_app.storage import connect, get_conversion, load_datasets
from expense_app.web_form import handle_submission
from fake_bank import TEST_KEY, FakeBank, running

HERE = Path(__file__).parent
DATASETS = HERE.parents[1] / "datasets"
HOTEL = {
    "employee": "E-117",
    "date": "2027-04-15",
    "category": "lodging",
    "amount": "642.20",
    "tax": "57.80",
    "currency": "CAD",
    "description": "Hotel, Calgary, two nights",
}
policy = load_policy(HERE / "policy.json")


def fresh_db(folder: Path, name: str) -> Path:
    path = folder / f"{name}.db"
    con = connect(path)
    load_datasets(con, DATASETS)
    con.close()
    return path


def outcome(db: Path) -> str:
    con = connect(db)
    rate, rate_date, total = get_conversion(
        con, "X-1202" if "import" in db.name else "X-1201"
    )
    requests = con.execute("SELECT COUNT(*) FROM approval_requests").fetchone()[0]
    return (
        f"rate {rate} ({rate_date})  total {total} USD  approval requests: {requests}"
    )


with running(FakeBank()) as url, tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    rates = BankRateClient(url, TEST_KEY)

    cli_db = fresh_db(folder, "cli")
    env = {
        **os.environ,
        "EXPENSE_DB": str(cli_db),
        "EXPENSE_POLICY": str(HERE / "policy.json"),
        "BANK_RATES_URL": url,
        "BANK_RATES_API_KEY": TEST_KEY,
    }
    args = [
        "--employee",
        "E-117",
        "--date",
        "2027-04-15",
        "--category",
        "lodging",
        "--amount",
        "642.20",
        "--tax",
        "57.80",
        "--currency",
        "CAD",
        "--submitted",
        "2027-04-16",
    ]
    subprocess.run(
        [sys.executable, "-m", "expense_app.cli", *args],
        cwd=HERE,
        env=env,
        check=True,
        capture_output=True,
    )

    web_db = fresh_db(folder, "web")
    handle_submission(HOTEL, connect(web_db), policy, rates)

    # the feed's first line is the April 14 dinner
    import_db = fresh_db(folder, "import")
    run_import(HERE / "card_feed.csv", connect(import_db), policy, rates)

    print("Mei Chen's Calgary hotel, April 15: C$642.20 + C$57.80 tax = C$700.00")
    for name, db in [
        ("command line", cli_db),
        ("web form", web_db),
        ("nightly import", import_db),
    ]:
        print(f"  {name:<16}{outcome(db)}")
