"""Invalid input at the phone pages: refused, in words an employee can act on
(fictional case).

v1.6 removes the v1.0 form handler, which nothing has served since v1.4 and which took
the employee ID from the form, so these Chapter 13 tests now run through the pages that
replaced it, with Mei Chen signed in. Oracles as before: Chapter 9's rule that invalid
input is refused in business terms; Chapter 8's April 8 decision that spaces are a
formatting correction; and Renée Okafor's May 7 decision that a line dated after the day
it is submitted is refused.
"""

from datetime import date

import pytest
from expense_app.web_pages import handle

TODAY = date(2027, 5, 6)
LUNCH = {
    "date": "2027-04-12",
    "category": "meals",
    "total": "42.00",
    "action": "submit",
}
TOTAL = "Total paid, including tax and tip"


def submit(con, policy, user, **changes: str | None) -> tuple[int, str]:
    form = {
        field: value
        for field, value in {**LUNCH, **changes}.items()
        if value is not None
    }
    return handle(form, con, policy, None, user, TODAY)


def test_a_valid_lunch_is_saved(con, policy, mei) -> None:
    assert submit(con, policy, mei)[0] == 201


def test_spaces_around_an_amount_are_ignored(con, policy, mei) -> None:
    assert submit(con, policy, mei, total=" 42.00 ")[0] == 201


@pytest.mark.parametrize(
    "typed", ["forty", "12.3.4", "$42.00", "1,250.00", "NaN", "1E+3"]
)
def test_an_amount_that_is_not_a_plain_number_is_refused_in_words(
    con, policy, mei, typed
) -> None:
    status, page = submit(con, policy, mei, total=typed)
    assert status == 400
    assert (
        f"{TOTAL} must be a number like 42.50, not {typed!r}".replace("'", "&#x27;")
        in page
    )


def test_more_than_two_decimal_places_is_refused_in_words(con, policy, mei) -> None:
    status, page = submit(con, policy, mei, total="10.005")
    assert status == 400 and "more than two decimal places" in page


@pytest.mark.parametrize(
    ("field", "label"),
    [("date", "Date of the expense"), ("category", "What was it?"), ("total", TOTAL)],
)
def test_a_missing_field_is_named(con, policy, mei, field, label) -> None:
    status, page = submit(con, policy, mei, **{field: None})
    assert status == 400 and f"{label} is missing." in page


def test_a_blank_field_counts_as_missing(con, policy, mei) -> None:
    status, page = submit(con, policy, mei, total="  ")
    assert status == 400 and f"{TOTAL} is missing." in page


def test_a_line_dated_after_today_is_refused(con, policy, mei) -> None:
    status, page = submit(con, policy, mei, date="2027-07-06")
    assert status == 400 and "submitted before the expense date" in page
