"""Tests for where_imports_come_from.py: each kind of source, and no import happens."""

import sys

import pytest
from where_imports_come_from import source_of


def test_standard_library_modules_come_with_python() -> None:
    assert source_of("decimal") == "standard library"
    assert source_of("csv") == "standard library"


def test_the_projects_own_module_is_found_in_its_folder() -> None:
    assert source_of("expense_rules") == "this project (expense_rules.py)"


def test_an_unknown_name_is_not_found() -> None:
    assert source_of("expense_report").startswith("not found")


def test_the_install_name_can_differ_from_the_import_name() -> None:
    if source_of("dateutil").startswith("not found"):
        pytest.skip("python-dateutil is not installed in this environment")
    assert source_of("dateutil").startswith("installed package python-dateutil ")


def test_asking_where_a_package_is_does_not_import_it() -> None:
    source_of("pandas")
    assert "pandas" not in sys.modules
