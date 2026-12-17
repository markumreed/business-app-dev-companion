"""EP-7.4 and 7.6 after the Chapter 6 decisions (fictional case).

A7  the $60 limit applies to each attendee listed on the meal
A8  "per day" means the calendar day of the expense date
A5  a claim submitted on day 60 is on time
"""

from collections import defaultdict
from datetime import date
from decimal import Decimal

MEAL_LIMIT_PER_PERSON = Decimal("60.00")
SUBMISSION_WINDOW_DAYS = 60


def meal_limit(attendees: int) -> Decimal:
    if attendees < 1:
        raise ValueError("a meal has at least one attendee")
    return MEAL_LIMIT_PER_PERSON * attendees


def meals_within_limit(meals: list[dict]) -> dict[date, bool]:
    """One employee's meals, grouped by calendar day (A8).

    The day's limit counts the employee once, plus each additional attendee
    listed on a meal (A7).
    """
    totals: dict[date, Decimal] = defaultdict(Decimal)
    guests: dict[date, int] = defaultdict(int)
    for meal in meals:
        totals[meal["date"]] += meal["total"]
        guests[meal["date"]] += meal["attendees"] - 1
    return {day: totals[day] <= meal_limit(1 + guests[day]) for day in sorted(totals)}


def submitted_in_time(expense_date: date, submitted: date) -> bool:
    # A5: day 60 included
    return (submitted - expense_date).days <= SUBMISSION_WINDOW_DAYS
