"""Checks for Appendix A's claims (run with the book's pinned packages)."""

from decimal import Decimal

import numpy as np
import pytest
from assistant_summary import summarize
from chart import FIGURE, draw, totals
from matplotlib import image
from receipt_rule import checks, checks_flawed
from validate_amount import parse_amount


def test_elif_hides_the_second_rule():
    assert checks_flawed(Decimal("500.00")) == ["receipt"]
    assert checks(Decimal("500.00")) == ["receipt", "approval"]
    assert checks(Decimal("75.00")) == [] and checks(Decimal("499.99")) == ["receipt"]


def test_the_assistant_compares_text():
    week = [{"id": "A", "amount": "189.00"}, {"id": "B", "amount": "9.50"}]
    assert summarize(week) == (198.5, ["B"])  # "9.50" > "75": "9" sorts after "7"
    assert "189.00" < "75" and "9.50" > "75" and "75.00" > "75"


@pytest.mark.parametrize(
    ("text", "amount"), [("$1,189.00", "1189.00"), (" 58 ", "58.00"), ("0.01", "0.01")]
)
def test_parse_amount_accepts(text, amount):
    assert parse_amount(text) == Decimal(amount)


@pytest.mark.parametrize("text", ["58.005", "0", "-12.00", "fifty", "NaN", "Infinity"])
def test_parse_amount_rejects(text):
    with pytest.raises(ValueError):
        parse_amount(text)


def test_category_totals_match_the_region_totals():
    assert sum(totals().values()) == 1119601 + 1179933 + 1005891  # arrays_and_frames


def test_seeded_simulation_repeats():
    first = np.random.default_rng(seed=7).integers(10, 201, size=20)
    again = np.random.default_rng(seed=7).integers(10, 201, size=20)
    assert np.array_equal(first, again)


def test_the_figure_is_what_the_code_draws(tmp_path):
    drawn = tmp_path / "spending-by-category.png"
    draw(drawn)
    assert np.array_equal(image.imread(drawn), image.imread(FIGURE))
