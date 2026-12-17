"""Run the Given-When-Then scenarios in ep7_rules.feature against the rules.

A tiny step matcher stands in for a tool such as Cucumber: each step's
wording maps to one action.
"""

import re
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from decision_table import EP7_TABLE, decide
from meal_rules import meals_within_limit, submitted_in_time


def scenarios(path: Path) -> list[tuple[str, list[str]]]:
    found = []
    for block in path.read_text(encoding="utf-8").split("Scenario: ")[1:]:
        lines = [line.strip() for line in block.strip().splitlines()]
        found.append((lines[0], lines[1:]))
    return found


def run(steps: list[str]) -> None:
    world: dict = {}
    for step in steps:
        if m := re.fullmatch(r"Given an expense line totaling \$([\d.]+)", step):
            world["result"] = decide(EP7_TABLE, Decimal(m[1]))
        elif m := re.fullmatch(r"Given an expense dated (\S+)", step):
            world["dated"] = date.fromisoformat(m[1])
        elif m := re.fullmatch(r"When the employee submits it on (\S+)", step):
            world["on_time"] = submitted_in_time(
                world["dated"], date.fromisoformat(m[1])
            )
        elif m := re.fullmatch(
            r"Given a meal totaling \$([\d.]+) for (\d+) attendees on (\S+)", step
        ):
            meal = {
                "date": date.fromisoformat(m[3]),
                "total": Decimal(m[1]),
                "attendees": int(m[2]),
            }
            world["meal_ok"] = meals_within_limit([meal])[meal["date"]]
        elif step == "When the employee submits it":
            pass
        elif m := re.fullmatch(
            r"(?:Then|And) it (does not )?requires? manager approval", step
        ):
            assert world["result"][0] is (m[1] is None)
        elif m := re.fullmatch(
            r"(?:Then|And) it (does not )?requires? a receipt", step
        ):
            assert world["result"][1] is (m[1] is None)
        elif m := re.fullmatch(r"Then the claim is (on time|late)", step):
            assert world["on_time"] is (m[1] == "on time")
        elif m := re.fullmatch(r"Then the meal is (within|over) the limit", step):
            assert world["meal_ok"] is (m[1] == "within")
        else:
            raise AssertionError(f"no step definition for: {step}")


SCENARIOS = scenarios(Path(__file__).with_name("ep7_rules.feature"))


@pytest.mark.parametrize(
    ("name", "steps"), SCENARIOS, ids=[name for name, _ in SCENARIOS]
)
def test_scenario(name: str, steps: list[str]) -> None:
    run(steps)
