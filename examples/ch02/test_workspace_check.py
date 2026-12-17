"""Tests for the workspace check's decisions.

Each test supplies its own inputs, so the expected results come from the rule
being checked ("3.12 or newer", "a venv has its own prefix"), not from whatever
machine runs the tests.
"""

from workspace_check import (
    missing_packages,
    python_is_recent_enough,
    running_in_virtual_environment,
)


def test_python_version_boundary() -> None:
    assert python_is_recent_enough((3, 11, 9)) is False
    assert python_is_recent_enough((3, 12, 0)) is True
    assert python_is_recent_enough((3, 13, 1)) is True


def test_virtual_environment_is_recognized_by_its_own_prefix() -> None:
    assert running_in_virtual_environment("/proj/.venv", "/usr") is True
    assert running_in_virtual_environment("/usr", "/usr") is False


def test_missing_packages_lists_only_what_cannot_be_imported() -> None:
    installed = {"pytest"}
    assert missing_packages(
        ["pytest", "requests"], is_installed=installed.__contains__
    ) == ["requests"]
    assert missing_packages(["pytest"], is_installed=installed.__contains__) == []
