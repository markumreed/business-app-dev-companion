"""v1.4's phone pages: Check saves nothing, errors keep what was typed, checks pass.

v1.6: each request comes from a signed-in employee (Mei Chen), not a typed ID.
"""

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from a11y_check import check
from expense_app.preview import preview_expense
from expense_app.web_pages import entry_page, handle, preview_page
from observations import load, problems
from test_preview import stored

HERE = Path(__file__).parent
LUNCH = {"date": "2027-05-21", "category": "client_entertainment", "total": "48.20",
         "tip": "7.20", "currency": "USD"}  # fmt: skip
TODAY = date(2027, 5, 24)


def test_checking_a_line_saves_nothing(con, policy, published_rates, mei):
    before = stored(con)
    status, page = handle(
        {**LUNCH, "action": "check"}, con, policy, published_rates, mei, TODAY
    )
    assert status == 200 and "Not sent yet" in page
    assert stored(con) == before


def test_the_total_includes_the_tip(con, policy, published_rates, mei):
    """Finding 1-I1: the tip is part of the total, so it cannot be counted twice."""
    status, page = handle(
        {**LUNCH, "action": "submit"}, con, policy, published_rates, mei, TODAY
    )
    assert status == 201 and ": 48.20 USD. No approval needed." in page


def test_submit_decides_again_and_names_the_approver(con, policy, published_rates, mei):
    dinner = {**LUNCH, "date": "2027-05-27", "total": "530.00", "tip": "75.00"}
    status, page = handle(
        {**dinner, "action": "submit"}, con, policy, published_rates, mei, TODAY
    )
    assert status == 400  # dated after the session day: refused, as in v1.2
    status, page = handle({**dinner, "action": "submit"}, con, policy,
                          published_rates, mei, date(2027, 5, 28))  # fmt: skip
    assert status == 201 and "Sent to Aisha Rahman for approval." in page


@pytest.mark.parametrize(
    ("change", "field", "message"),
    [
        ({"total": "$48.20"}, "total", "must be a number like 42.50"),
        ({"date": "5/21/2027"}, "date", "Date of the expense is not a date."),
        ({"tip": "60.00"}, "total", "The total must include the tip and tax."),
    ],
)
def test_an_error_keeps_what_was_typed(
    con, policy, published_rates, mei, change, field, message
):
    """Finding 1-I5: nothing typed is lost, and the message sits with its field."""
    form = {**LUNCH, **change, "action": "check"}
    status, page = handle(form, con, policy, published_rates, mei, TODAY)
    assert status == 400 and message in page
    assert f'id="{field}-error"' in page and f'aria-describedby="{field}-error"' in page
    for name, value in form.items():
        if name not in ("action", "category", "currency"):
            assert f'value="{value}"' in page


def test_v1_4_pages_pass_the_automated_checks(con, policy, published_rates, mei):
    preview = preview_expense(
        con,
        policy,
        published_rates,
        "E-117",
        date(2027, 5, 21),
        "meals",
        Decimal("41.00"),
        tip=Decimal("7.20"),
    )
    _, error_page = handle({**LUNCH, "total": "x", "action": "check"}, con, policy,
                           published_rates, mei, TODAY)  # fmt: skip
    for page in (entry_page(mei, {}), error_page, preview_page(LUNCH, preview)):
        assert [title for title, _, found in check(page) if found] == []


def test_the_v1_3_form_fails_them():
    found = check((HERE / "before_form.html").read_text(encoding="utf-8"))
    assert len([title for title, _, problems in found if problems]) == 4


def test_every_recommendation_traces_to_what_participants_did_or_said():
    assert problems(load()) == []
