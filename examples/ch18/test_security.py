"""v1.6's security review as tests: injection into SQL and into pages, and the
supply-chain configuration (fictional case).

Oracles: OWASP Top 10:2025 A05 (untrusted input must never become part of a query or a
page as code) and GitHub's required keys for dependabot.yml.
"""

import ast
from datetime import date
from pathlib import Path

import pytest
import yaml
from expense_app.domain import Employee
from expense_app.web_pages import entry_page, handle

HERE = Path(__file__).parent
APP = HERE / "expense_app"
SQL_CALLS = {"execute", "executemany", "executescript"}
PAYLOADS = ['<script>alert("x")</script>', '"><img src=x onerror=alert(1)>']


def unfixed_queries() -> list[str]:
    """Each SQL call whose text isn't written in the code (a string literal)."""
    found = []
    for module in sorted(APP.glob("*.py")):
        for node in ast.walk(ast.parse(module.read_text(encoding="utf-8"))):
            if (
                isinstance(node, ast.Call)
                and getattr(node.func, "attr", "") in SQL_CALLS
            ):
                text = node.args[0]
                fixed = isinstance(text, ast.Constant) and isinstance(text.value, str)
                # v1.7: the migration runner runs scripts written in migrations.py
                runner = module.name == "migrations.py" and ast.unparse(
                    text
                ).startswith("f'BEGIN;\\n{script}")
                if not (fixed or runner):
                    found.append(f"{module.name}:{node.lineno} {ast.unparse(text)}")
    return found


def test_every_query_is_fixed_text_with_values_passed_separately():
    assert unfixed_queries() == []


@pytest.mark.parametrize("payload", PAYLOADS)
def test_typed_text_is_shown_never_run(con, policy, published_rates, mei, payload):
    line = {"date": "2027-06-14", "category": "meals", "total": "18.40",
            "description": payload}  # fmt: skip
    pages = [
        handle({**line, "action": "check"}, con, policy, published_rates, mei,
               date(2027, 6, 15))[1],  # the preview carries it in a hidden field
        handle({**line, "total": "x", "action": "check"}, con, policy, published_rates,
               mei, date(2027, 6, 15))[1],  # the error page shows it again
    ]  # fmt: skip
    for page in pages:
        assert payload not in page and "&lt;" in page


def test_a_name_from_the_records_is_escaped_too(con):
    odd = Employee("E-117", "<b>Mei</b>", "employee", "E-103", "West")
    page = entry_page(odd, {})
    assert "<b>Mei</b>" not in page and "&lt;b&gt;Mei&lt;/b&gt;" in page


def test_dependabot_watches_the_tools_and_the_actions_every_week():
    config = yaml.safe_load((HERE / ".github" / "dependabot.yml").read_text())
    assert config["version"] == 2
    watched = {u["package-ecosystem"]: u for u in config["updates"]}
    assert set(watched) == {"pip", "github-actions"}
    assert all(u["directory"] == "/" for u in watched.values())
    assert all(u["schedule"]["interval"] == "weekly" for u in watched.values())
    assert (HERE / "requirements-dev.txt").exists()  # what "pip" reads
    assert (HERE / ".github" / "workflows" / "checks.yml").exists()  # and actions
