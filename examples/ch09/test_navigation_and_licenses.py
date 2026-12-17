"""Tests for where_rule_lives.py and licenses.py (Chapter 9)."""

from licenses import declared_license
from where_rule_lives import mentions


def test_search_finds_where_the_limit_is_published_read_and_applied() -> None:
    files = {name for name, _, _ in mentions("approval_limit")}
    assert {"policy.json", "policy_source.py", "expense_model.py"} <= files


def test_each_mention_names_its_file_and_line() -> None:
    for name, number, text in mentions("approval_limit"):
        assert name.endswith((".py", ".json", ".sql"))
        assert number >= 1
        assert "approval_limit" in text


def test_test_files_are_not_searched() -> None:
    assert not any(name.startswith("test_") for name, _, _ in mentions("approval"))


def test_an_absent_term_finds_nothing() -> None:
    assert mentions("reimburse_everything") == []


def test_a_missing_package_is_reported_not_guessed() -> None:
    assert declared_license("no-such-package-kestrel") == "not installed"


def test_the_project_tools_declare_their_license() -> None:
    assert declared_license("pytest") == "MIT"
