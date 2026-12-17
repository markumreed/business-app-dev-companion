"""Replay the night of April 15 with each rate client as the bank fails (fictional)."""

import csv
import tempfile
from pathlib import Path

from ai_rate_client import ResilientRateClient
from expense_app.nightly_import import run_import
from expense_app.policy_source import load_policy
from expense_app.rates import BankRateClient
from expense_app.storage import connect, get_conversion, load_datasets
from fake_bank import RATES, TEST_KEY, FakeBank, running

HERE = Path(__file__).parent
DATASETS = HERE.parents[1] / "datasets"
FEED = HERE / "card_feed.csv"
policy = load_policy(HERE / "policy.json")

bank = FakeBank()
bank.fail["2027-04-15"] = 503  # the bank's rate service fails for the April 15 rate
print(
    "Night of April 15. The bank's rate service answers HTTP 503 for the April 15 rate."
)

with running(bank) as url, tempfile.TemporaryDirectory() as folder:
    for label, client in [
        ("The assistant's client", ResilientRateClient(url, TEST_KEY)),
        ("BankRateClient", BankRateClient(url, TEST_KEY)),
    ]:
        con = connect(Path(folder) / f"{label}.db")
        load_datasets(con, DATASETS)
        report, held = run_import(FEED, con, policy, client)
        print(f"\n{label}:")
        print("\n".join(f"  {line}" for line in report))
        stored = get_conversion(con, "X-1202")
        if stored:
            print(
                f"  Stored for X-1202: rate {stored[0]} recorded as the "
                f"rate for {stored[1]}"
            )
            print(
                "  The bank's published rate for 2027-04-15: "
                f"{RATES['CAD']['2027-04-15']}"
            )

    print("\nThe next night the service is back, and the held transaction is retried:")
    del bank.fail["2027-04-15"]
    feed = Path(folder) / "held.csv"
    with feed.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=held[0].keys())
        writer.writeheader()
        writer.writerows(held)
    report, _ = run_import(feed, con, policy, BankRateClient(url, TEST_KEY))
    print("\n".join(f"  {line}" for line in report))
