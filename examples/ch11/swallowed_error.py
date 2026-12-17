"""What a broad `except` does to the nightly import when the card provider renames
a column (a constructed teaching example; fictional data).

The swallowing version catches every exception "to keep the import running".
v1.0's import catches only RateUnavailable and the rejections it can explain, so
anything else stops the run where an operator will see it.
"""

import sqlite3
import tempfile
from datetime import date
from pathlib import Path

from expense_app.csv_io import money, read_rows
from expense_app.domain import ExpensePolicy
from expense_app.nightly_import import run_import
from expense_app.policy_source import load_policy
from expense_app.rates import BankRateClient, RateSource
from expense_app.services import submit_expense
from expense_app.storage import connect, load_datasets
from fake_bank import TEST_KEY, FakeBank, running

HERE = Path(__file__).parent


def import_swallowing(
    feed: Path, con: sqlite3.Connection, policy: ExpensePolicy, rates: RateSource
) -> tuple[int, int]:
    saved = skipped = 0
    for row in read_rows(feed):
        try:
            submit_expense(
                con,
                policy,
                rates,
                row["employee_id"],
                date.fromisoformat(row["date"]),
                row["category"],
                money(row["amount"]),
                money(row["tax"]),
                money(row["tip"]),
                row["currency"],
                row["description"],
            )
            saved += 1
        except Exception:  # "never let one bad line stop the import"
            skipped += 1
    return saved, skipped


def main() -> None:
    policy = load_policy(HERE / "policy.json")
    with tempfile.TemporaryDirectory() as folder, running(FakeBank()) as url:
        rates = BankRateClient(url, TEST_KEY)
        feed = Path(folder) / "card_feed.csv"
        text = (HERE / "card_feed.csv").read_text(encoding="utf-8")
        header, rest = text.split("\n", 1)
        feed.write_text(header.replace(",amount,", ",amount_local,") + "\n" + rest)
        print("The card provider renames one column: amount -> amount_local")

        con = connect(Path(folder) / "a.db")
        load_datasets(con, HERE.parents[1] / "datasets")
        saved, skipped = import_swallowing(feed, con, policy, rates)
        print(
            f"  except Exception:   {saved} saved, {skipped} skipped, run reported OK"
        )

        con = connect(Path(folder) / "b.db")
        load_datasets(con, HERE.parents[1] / "datasets")
        try:
            run_import(feed, con, policy, rates)
        except KeyError as error:
            print(f"  v1.0 run_import:    stopped, KeyError: {error}")


if __name__ == "__main__":
    main()
