"""Invalid input at the web form: refused, in words an employee can act
on (fictional case).

Written before the v1.2 fixes. Oracles: Chapter 9's rule that invalid input is refused
in business terms; Chapter 8's April 8 decision that spaces are a formatting
correction; and Renée Okafor's May 7 decision that a line dated after the day it is
submitted is refused.
"""

from datetime import date

import pytest
from expense_app.web_form import handle_submission

TODAY = date(2027, 5, 6)
LUNCH = {
    "employee": "E-117",
    "date": "2027-04-12",
    "category": "meals",
    "amount": "42.00",
    "submitted": "2027-05-06",
}


def submit(con, policy, **changes: str | None) -> tuple[int, str]:
    form = {
        field: value
        for field, value in {**LUNCH, **changes}.items()
        if value is not None
    }
    return handle_submission(form, con, policy, None)


def test_a_valid_lunch_is_saved(con, policy) -> None:
    assert submit(con, policy)[0] == 201


def test_spaces_around_an_amount_are_ignored(con, policy) -> None:
    assert submit(con, policy, amount=" 42.00 ")[0] == 201


@pytest.mark.parametrize(
    "typed", ["forty", "12.3.4", "$42.00", "1,250.00", "NaN", "1E+3"]
)
def test_an_amount_that_is_not_a_plain_number_is_refused_in_words(
    con, policy, typed
) -> None:
    expected = f"Not saved: amount must be a number like 42.50, not {typed!r}"
    assert submit(con, policy, amount=typed) == (400, expected)


def test_more_than_two_decimal_places_is_refused_in_words(con, policy) -> None:
    expected = "Not saved: amount has more than two decimal places: '10.005'"
    assert submit(con, policy, amount="10.005") == (400, expected)


@pytest.mark.parametrize("field", ["employee", "date", "category", "amount"])
def test_a_missing_field_is_named(con, policy, field) -> None:
    assert submit(con, policy, **{field: None}) == (400, f"Not saved: missing {field}")


def test_a_blank_field_counts_as_missing(con, policy) -> None:
    assert submit(con, policy, amount="  ") == (400, "Not saved: missing amount")


def test_a_line_dated_after_today_is_refused(con, policy) -> None:
    form = {**LUNCH, "date": "2027-07-06"}
    # the form's usual case: the employee doesn't type a submission date
    del form["submitted"]
    expected = (400, "Not saved: submitted before the expense date")
    assert handle_submission(form, con, policy, None, today=TODAY) == expected
