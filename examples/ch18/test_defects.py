"""D-1 and D-2: the reported failures, the tests that would have caught them, and the
rule that prevents their cause (v1.3; Kestrel Ridge Outfitters, fictional).

Oracles: A1 ($500.00 or more), A3 (the total paid), A6 and rule 7.7 (the bank's rate for
the expense date, applied before any rule), the card provider's feed v2 specification
("charged" includes the gratuity), and Chapter 11's decision that every interface
submits through the service layer.
"""

from decimal import Decimal
from pathlib import Path

import pytest
from expense_app.csv_io import read_rows
from expense_app.nightly_import import run_import
from find_rule_calls import report
from plan import PLAN

HERE = Path(__file__).parent
FIELDS = "card_ref,employee_id,date,category,charged,gratuity,currency,description"


def import_one(tmp_path, con, policy, rates, row: str) -> str:
    """Import one feed v2 transaction; return the report line after the reference."""
    feed = tmp_path / "feed.csv"
    feed.write_text(f"{FIELDS}\n{row}\n", encoding="utf-8")
    report_lines, held = run_import(feed, con, policy, rates)
    assert held == []
    return report_lines[0].split("  ", 1)[1]


# Step 7: the original failing tests, from the two reports
def test_d1_sofias_lyon_hotel_goes_to_her_manager(
    tmp_path, con, policy, published_rates
):
    row = 'C-60407,E-115,2027-05-06,lodging,480.00,0.00,EUR,"Hotel, Lyon"'
    observed = import_one(tmp_path, con, policy, published_rates, row)
    assert observed.endswith("480.00 EUR = 514.32 USD, approval REQUIRED")


def test_d2_juns_dinner_is_recorded_at_what_was_charged(
    tmp_path, con, policy, published_rates
):
    row = (
        'C-60405,E-114,2027-05-11,client_entertainment,470.00,40.00,USD,"Client dinner"'
    )
    observed = import_one(tmp_path, con, policy, published_rates, row)
    assert observed.endswith("470.00 USD = 470.00 USD, approval not required")


# Step 9: additional tests. Every plan case, sent through the card import,
# gets the plan's outcome.
@pytest.mark.parametrize("case", PLAN, ids=[case.case_id for case in PLAN])
def test_the_card_import_meets_the_plan(tmp_path, con, policy, published_rates, case):
    charged = Decimal(case.amount) + Decimal(case.tax) + Decimal(case.tip)
    row = (
        f"C-1,{case.who},{case.day},{case.category},{charged},"
        f"{case.tip},{case.currency},plan"
    )
    observed = import_one(tmp_path, con, policy, published_rates, row)
    if case.expected.startswith("refused: "):
        assert observed == "REJECTED: " + case.expected.removeprefix("refused: ")
    else:
        total, approval, _ = case.expected.split("; ")
        needed = "not required" if approval == "no approval" else "REQUIRED"
        assert observed.endswith(f"= {total}, approval {needed}")


def test_every_line_of_may_12_is_recorded_at_what_was_charged(
    con, policy, published_rates
):
    feed = HERE / "card_feed_2027-05-12.csv"
    report_lines, _ = run_import(feed, con, policy, published_rates)
    for row, line in zip(read_rows(feed), report_lines, strict=True):
        assert f": {row['charged']} {row['currency']} = " in line, line


# The cause: a second path through the rules. Chapter 11's decision,
# now checked automatically.
def test_no_interface_applies_the_rules_itself():
    assert report(HERE / "expense_app") == []
