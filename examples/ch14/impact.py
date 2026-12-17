"""Step 10: which lines did v1.2.1 save wrongly on the three nights it ran,
and in which direction?

Every line is judged by the oracles, not by v1.3: the total is what the card was
charged (feed v2 specification); the U.S.-dollar total uses the bank's rate for the
expense date (A6, rule 7.7); a line of $500.00 or more needs approval (A1; every
cardholder here is an employee).
"""

import json
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from expense_app.csv_io import read_rows
from runs import run_night

HERE = Path(__file__).parent
NIGHTS = ["2027-05-12", "2027-05-13", "2027-05-14"]
TABLE = json.loads((HERE / "bank_rates.json").read_text(encoding="utf-8"))
LIMIT, CENT = Decimal("500.00"), Decimal("0.01")


def oracle(row: dict[str, str]) -> tuple[Decimal, bool]:
    """The correct U.S.-dollar total and whether the line needs approval."""
    charged, currency = Decimal(row["charged"]), row["currency"]
    rate = Decimal("1") if currency == "USD" else Decimal(TABLE[currency][row["date"]])
    usd = (charged * rate).quantize(CENT, ROUND_HALF_UP)
    return usd, usd >= LIMIT


findings: dict[str, list[str]] = {
    "Total overstated (gratuity counted twice)": [],
    "Approval skipped, $500.00 or more": [],
    "Approval required, under $500.00": [],
}
lines = disagree_v13 = 0
overstated_usd = Decimal("0.00")
for night in NIGHTS:
    feed = HERE / f"card_feed_{night}.csv"
    rows = {row["card_ref"]: row for row in read_rows(feed)}
    for version in ("before", "."):
        for result in run_night(version, feed):
            row = rows[result["ref"]]
            usd, needs = oracle(row)
            wrong_total = Decimal(result["total"]) != Decimal(row["charged"])
            wrong = (
                wrong_total
                or Decimal(result["usd"]) != usd
                or result["approval"] != needs
            )
            if version == ".":
                disagree_v13 += wrong
                continue
            lines += 1
            who = f"{row['card_ref']} {row['employee_id']} {row['date'][5:]}"
            if wrong_total:
                over = Decimal(result["total"]) - Decimal(row["charged"])
                overstated_usd += Decimal(result["usd"]) - usd
                findings["Total overstated (gratuity counted twice)"].append(
                    f"{who} +{over} {row['currency']}"
                )
            if needs and not result["approval"]:
                findings["Approval skipped, $500.00 or more"].append(f"{who} ${usd}")
            if result["approval"] and not needs:
                findings["Approval required, under $500.00"].append(f"{who} ${usd}")

print(
    f"v1.2.1, nights of May 12 to 14: {lines} lines saved; checked against the oracles"
)
for finding, cases in findings.items():
    print(f"\n{finding}: {len(cases)}")
    for start in range(0, len(cases), 2):
        print(
            "  "
            + "  ".join(f"{case:<31}" for case in cases[start : start + 2]).rstrip()
        )
print(f"\nTotal overstatement: ${overstated_usd} in U.S. dollars")
print(f"v1.3 on the same three feeds: {disagree_v13} lines disagree with the oracles")
