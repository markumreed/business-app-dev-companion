"""Acceptance tests for the v0.6 command-line tool, written before the
code (fictional data).

Each test names the requirement it checks. FR-1: flag lines of $500.00 or more.
FR-2: record the approver and policy version. FR-3: tell the submitter before
anything else happens. FR-4: report the receipt rule. FR-5: store each line durably
under a unique ID. The `db` fixture (conftest.py) gives each test a fresh database
loaded with the synthetic datasets.
"""

from pathlib import Path

import pytest
from expense_cli import main
from expense_db import connect, get_expense

HERE = Path(__file__).parent
HOTEL = [
    "--employee",
    "E-114",
    "--date",
    "2027-04-12",
    "--category",
    "lodging",
    "--amount",
    "462.13",
    "--tax",
    "37.87",
    "--receipt",
    "--submitted",
    "2027-04-13",
]


def run(db: Path, *args: str, policy: Path = HERE / "policy.json") -> int:
    return main(["--db", str(db), "--policy", str(policy), *args])


def test_fr1_fr2_fr3_line_of_500_opens_a_request_to_the_manager(
    db: Path, capsys
) -> None:
    assert run(db, "submit", *HOTEL) == 0
    out = capsys.readouterr().out
    assert "Saved X-1201 for Jun Park" in out
    assert "Approval: required (rule 7.2), request R-0001 sent to Aisha Rahman" in out
    assert "Policy: EP-7 rev. 2027-03-22" in out


def test_fr1_line_under_500_needs_no_approval(db: Path, capsys) -> None:
    args = [*HOTEL]
    args[args.index("37.87")] = "37.86"
    assert run(db, "submit", *args) == 0
    assert "Approval: not required" in capsys.readouterr().out


def test_fr4_missing_receipt_is_reported(db: Path, capsys) -> None:
    args = [a for a in HOTEL if a != "--receipt"]
    assert run(db, "submit", *args) == 0
    assert "Receipt:  required (rule 7.3), NOT ATTACHED" in capsys.readouterr().out


def test_fr5_saved_line_is_retrievable_after_the_program_ends(db: Path) -> None:
    run(db, "submit", *HOTEL)
    assert str(get_expense(connect(db), "X-1201").total_paid) == "500.00"


def test_unknown_employee_is_refused_and_nothing_is_saved(db: Path, capsys) -> None:
    args = [*HOTEL]
    args[args.index("E-114")] = "E-999"
    assert run(db, "submit", *args) == 2
    assert "unknown employee E-999" in capsys.readouterr().err
    assert get_expense(connect(db), "X-1201") is None


def test_amount_with_symbols_is_rejected(db: Path) -> None:
    args = [*HOTEL]
    args[args.index("462.13")] = "$462.13"
    with pytest.raises(SystemExit) as stopped:
        run(db, "submit", *args)
    assert stopped.value.code == 2


def test_date_in_another_form_is_rejected(db: Path) -> None:
    args = [*HOTEL]
    args[args.index("2027-04-12")] = "4/12/2027"
    with pytest.raises(SystemExit) as stopped:
        run(db, "submit", *args)
    assert stopped.value.code == 2


def test_list_shows_new_line_with_status(db: Path, capsys) -> None:
    run(db, "submit", *HOTEL)
    capsys.readouterr()
    assert run(db, "list", "--employee", "E-114") == 0
    line = next(
        text for text in capsys.readouterr().out.splitlines() if "X-1201" in text
    )
    assert line.split() == [
        "X-1201",
        "2027-04-12",
        "lodging",
        "500.00",
        "approval",
        "request:",
        "pending",
    ]


def test_list_since_shows_only_recent_lines(db: Path, capsys) -> None:
    run(db, "submit", *HOTEL)
    capsys.readouterr()
    assert run(db, "list", "--employee", "E-114", "--since", "2027-04-01") == 0
    lines = capsys.readouterr().out.splitlines()
    assert [text.split()[0] for text in lines[1:]] == ["X-1201"]
