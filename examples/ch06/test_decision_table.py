from decimal import Decimal

import pytest
from check_tables import AI_TABLE
from decision_table import BOUNDARY_POINTS, EP7_TABLE, check_table, decide


def test_team_table_has_no_gaps_or_overlaps() -> None:
    assert check_table(EP7_TABLE, BOUNDARY_POINTS) == []


def test_ai_table_overlaps_exactly_at_500() -> None:
    assert check_table(AI_TABLE, BOUNDARY_POINTS) == [
        "500.00: overlap, rules R2, R3 all match"
    ]


def test_decide_refuses_an_ambiguous_table() -> None:
    with pytest.raises(ValueError):
        decide(AI_TABLE, Decimal("500.00"))
