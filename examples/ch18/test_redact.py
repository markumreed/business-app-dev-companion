"""Redacted defect reports (v1.6): what redaction removes, and what it can't
(fictional case).

Oracles: Elena Vargas's June 15 rule that a defect report leaving the team holds no
names, employee IDs, email addresses, or card digits; and NIST IR 8053's caution that
data with any use left in it may still be linked back to the people it is about.
"""

from expense_app.redact import redact
from expense_app.storage import get_employee


def people(con):
    return [get_employee(con, row[0]) for row in con.execute("SELECT employee_id "
            "FROM employees")]  # fmt: skip


def test_names_ids_emails_and_card_digits_are_replaced(con):
    text = "Jun Park (E-114), jun.park@kestrelridge.example, Visa ending 0219, Aisha"
    assert redact(text, people(con)) == (
        "[name] ([employee ID]), [email], Visa ending [digits], [name]"
    )


def test_a_whole_card_number_is_replaced(con):
    assert redact("charged to 4000 1234 5678 9010", people(con)) == (
        "charged to [card number]"
    )


def test_redaction_misses_what_its_lists_do_not_hold(con):
    """A known limit, kept as a test: a surname alone isn't on the list, and a month
    written like a first name is replaced as if it were one."""
    assert redact("Rahman's queue, Jun 14", people(con)) == "Rahman's queue, [name] 14"
