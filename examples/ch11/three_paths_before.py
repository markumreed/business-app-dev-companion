"""Before v1.0: three paths into the application, each deciding rule 7.2 its own way.

A reconstruction of the code as it stood on April 21 (fictional case),
reduced to the decision.
"""

from decimal import Decimal

from expense_app.domain import ExpensePolicy

POLICY = ExpensePolicy(version="EP-7 rev. 2027-03-22")


def command_line(amount: Decimal, tax: Decimal) -> str:  # asks the policy (Chapter 9)
    return "required" if POLICY.requires_approval(amount + tax) else "not required"


# its own copy, written before A1 was decided
def web_form(amount: Decimal, tax: Decimal) -> str:
    return "required" if amount + tax > Decimal("500") else "not required"


# stores what the card provider sends
def nightly_import(amount: Decimal, tax: Decimal) -> str:
    return "never checked"


hotel = (Decimal("462.13"), Decimal("37.87"))  # a $500.00 hotel line, like X-1042
print("The same $500.00 hotel line through each path:")
for path in (command_line, web_form, nightly_import):
    print(f"  {path.__name__:<16}approval {path(*hotel)}")
