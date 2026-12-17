from datetime import date
from decimal import Decimal

from meal_rules import meals_within_limit

DAY = date(2027, 3, 8)
BREAKFAST = {"date": DAY, "total": Decimal("15.00"), "attendees": 1}


def test_guests_each_add_one_persons_limit() -> None:
    client_dinner = {"date": DAY, "total": Decimal("150.00"), "attendees": 3}
    # 165.00 <= 3 x 60.00
    assert meals_within_limit([BREAKFAST, client_dinner]) == {DAY: True}


def test_the_employee_counts_once_per_day() -> None:
    big_dinner = {"date": DAY, "total": Decimal("170.00"), "attendees": 3}
    # 185.00 > 180.00
    assert meals_within_limit([BREAKFAST, big_dinner]) == {DAY: False}
