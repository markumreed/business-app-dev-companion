"""Added April 13 after reviewing the assistant's draft: no policy, no decision."""

from pathlib import Path

from expense_db import connect, get_expense
from test_cli import HOTEL, run


def test_unreadable_policy_refuses_the_line_and_stores_nothing(
    db: Path, tmp_path: Path, capsys
) -> None:
    cut_off = tmp_path / "policy.json"
    cut_off.write_text(
        '{"version": "EP-7 rev. 2027-03-22", "approval_limit": ', encoding="utf-8"
    )
    assert run(db, "submit", *HOTEL, policy=cut_off) == 3
    assert "Not saved: cannot read the expense policy" in capsys.readouterr().err
    assert get_expense(connect(db), "X-1201") is None


def test_missing_policy_file_is_refused_the_same_way(db: Path, tmp_path: Path) -> None:
    assert run(db, "submit", *HOTEL, policy=tmp_path / "no_such_policy.json") == 3
    assert get_expense(connect(db), "X-1201") is None
