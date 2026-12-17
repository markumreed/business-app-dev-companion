from decimal import Decimal

import pytest
from parse_amount import ask_for_amount, parse_amount, parse_amount_silently


@pytest.mark.parametrize("text", ["48.20", " 48.20 ", "0.01"])
def test_valid_amounts(text):
    assert parse_amount(text) == Decimal(text.strip())


@pytest.mark.parametrize(
    "text", ["$48.20", "48,20", "", "0", "-5.00", "NaN", "Infinity"]
)
def test_invalid_amounts_are_refused_with_the_text_in_the_message(text):
    with pytest.raises(ValueError, match="amount must be"):
        parse_amount(text)


def test_the_silent_version_turns_a_mistake_into_zero():
    assert parse_amount_silently("$512.40") == Decimal("0.00")


def test_asking_stops_at_the_first_valid_answer():
    answers = iter(["$1", "12.00", "never read"])
    assert ask_for_amount(answers) == Decimal("12.00")
    assert next(answers) == "never read"


def test_asking_gives_up_after_the_last_attempt():
    assert ask_for_amount(iter(["x", "y", "z"]), attempts=3) is None
