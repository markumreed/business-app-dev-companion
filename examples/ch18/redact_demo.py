"""Theo's defect report of June 14, redacted, and what it still reveals (fictional
case; the report is a constructed teaching example).

Jun Park's hotel line is decided in a fresh copy of the book's data, so it is X-1201
there. After redaction, the report is checked against that database: how many lines
match the details it still contains?
"""

from datetime import date
from decimal import Decimal

from approval_queue import HERE, PublishedRates, fresh_database
from expense_app.policy_source import load_policies
from expense_app.redact import redact
from expense_app.services import submit_expense
from expense_app.storage import get_employee

DESCRIPTION = (
    "Hotel, Boise, three nights. Corporate card declined, "
    "paid with my personal Visa ending 0219"
)

if __name__ == "__main__":
    con = fresh_database()
    submit_expense(con, load_policies(HERE / "policies"), PublishedRates(), "E-114",
                   date(2027, 6, 10), "lodging", Decimal("560.00"), Decimal("52.00"),
                   description=DESCRIPTION, submitted=date(2027, 6, 11))  # fmt: skip
    people = [get_employee(con, row[0]) for row in con.execute("SELECT employee_id "
              "FROM employees")]  # fmt: skip
    report = redact((HERE / "defect_report.txt").read_text(encoding="utf-8"), people)
    print(report)
    # What's left: a city and a total. How many lines in the database have both?
    matches = con.execute(
        "SELECT expense_id, employee_id FROM expenses WHERE description LIKE ? "
        "AND amount_cents + tax_cents + tip_cents = ?",
        ("%Boise%", 61200),
    ).fetchall()
    print(f"Lines with 'Boise' and a total of 612.00: {len(matches)}, {matches}")
