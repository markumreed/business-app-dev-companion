"""Every interface goes through the service layer, so all give the same result.

v1.6: the web interface is the phone pages, with Mei Chen signed in.
"""

import os
import subprocess
import sys
from datetime import date
from pathlib import Path

from expense_app.nightly_import import run_import
from expense_app.rates import BankRateClient
from expense_app.web_pages import handle
from fake_bank import TEST_KEY

HERE = Path(__file__).parent
HOTEL = {
    "employee": "E-117",
    "date": "2027-04-15",
    "category": "lodging",
    "amount": "642.20",
    "tax": "57.80",
    "currency": "CAD",
    "submitted": "2027-04-16",
}
# The same line on the phone page: the total paid, tax included, and no employee ID
PAGE = {"date": "2027-04-15", "category": "lodging", "total": "700.00", "tax": "57.80",
        "currency": "CAD", "action": "submit"}  # fmt: skip
DAY = date(2027, 4, 16)


def cli(db_path: Path, url: str) -> subprocess.CompletedProcess:
    env = {
        **os.environ,
        "EXPENSE_DB": str(db_path),
        "EXPENSE_POLICY": str(HERE / "policies"),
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
    return subprocess.run(
        [sys.executable, "-m", "expense_app.cli", *args],
        cwd=HERE,
        env=env,
        capture_output=True,
        text=True,
    )


def test_command_line_converts_and_requests_approval(db_path, bank) -> None:
    result = cli(db_path, bank[1])
    assert result.returncode == 0, result.stderr
    assert "= 500.22 USD" in result.stdout and "sent to Aisha Rahman" in result.stdout


def test_phone_page_gives_the_same_result(con, policy, bank, mei) -> None:
    rates = BankRateClient(bank[1], TEST_KEY)
    status, page = handle(PAGE, con, policy, rates, mei, DAY)
    assert status == 201
    assert "Saved X-1201: 500.22 USD. Sent to Aisha Rahman for approval." in page


def test_nightly_import_gives_the_same_result(con, policy, bank) -> None:
    report, held = run_import(
        HERE / "card_feed.csv", con, policy, BankRateClient(bank[1], TEST_KEY)
    )
    assert held == [] and report[1].endswith("= 500.22 USD, approval REQUIRED")


def test_each_interface_reports_an_unavailable_rate_its_own_way(
    db_path, con, policy, bank, mei
):
    fake, url = bank
    fake.fail["2027-04-15"] = 503
    assert cli(db_path, url).returncode == 3
    status, _ = handle(PAGE, con, policy, BankRateClient(url, TEST_KEY), mei, DAY)
    assert status == 503
    report, held = run_import(
        HERE / "card_feed.csv", con, policy, BankRateClient(url, TEST_KEY)
    )
    assert [row["card_ref"] for row in held] == ["C-55121"] and "HELD" in report[1]


def test_bad_page_input_is_a_400(con, policy, mei) -> None:
    status, page = handle({**PAGE, "total": "700.0O"}, con, policy, None, mei, DAY)
    assert status == 400 and "Not saved yet" in page
