"""One rule, three styles (Chapter 7): which lines of a week need approval or a receipt.

The procedural version is one block of steps, with each limit written where it is used.
The modular version splits the steps into functions and names the limits. The
object-oriented version asks an ExpensePolicy, the v0.4 owner of every limit. All three
give the same answers today.
"""

from datetime import date
from decimal import Decimal

from expense_model import Expense, ExpensePolicy

WEEK = [  # Jun Park's week (fictional)
    Expense(
        "X-0701",
        "E-114",
        date(2027, 4, 5),
        "lodging",
        Decimal("189.00"),
        tax=Decimal("22.68"),
    ),
    Expense(
        "X-0702",
        "E-114",
        date(2027, 4, 6),
        "meals",
        Decimal("52.00"),
        tip=Decimal("10.40"),
    ),
    Expense("X-0703", "E-114", date(2027, 4, 7), "airfare", Decimal("500.00")),
]


# 1. Procedural: the steps in order, with the rule written where it is used.
def procedural(week: list[Expense]) -> list[tuple[str, list[str]]]:
    results = []
    for line in week:
        total = line.amount + line.tax + line.tip
        needs = []
        if total >= Decimal("500.00"):
            needs.append("approval")
        if total > Decimal("75.00"):
            needs.append("receipt")
        results.append((line.expense_id, needs))
    return results


# 2. Modular: small functions with named limits, usable from anywhere that imports them.
APPROVAL_LIMIT = Decimal("500.00")
RECEIPT_LIMIT = Decimal("75.00")


def total_paid(line: Expense) -> Decimal:
    return line.amount + line.tax + line.tip


def needs_for(total: Decimal) -> list[str]:
    checks = [("approval", total >= APPROVAL_LIMIT), ("receipt", total > RECEIPT_LIMIT)]
    return [name for name, needed in checks if needed]


def modular(week: list[Expense]) -> list[tuple[str, list[str]]]:
    return [(line.expense_id, needs_for(total_paid(line))) for line in week]


# 3. Object-oriented: the policy object owns the limits; the caller only asks.
def object_oriented(
    week: list[Expense], policy: ExpensePolicy
) -> list[tuple[str, list[str]]]:
    results = []
    for line in week:
        needs = []
        if policy.requires_approval(line):
            needs.append("approval")
        if policy.requires_receipt(line):
            needs.append("receipt")
        results.append((line.expense_id, needs))
    return results


def show(results: list[tuple[str, list[str]]]) -> str:
    return " | ".join(
        f"{line_id} {', '.join(needs) or 'nothing'}" for line_id, needs in results
    )


if __name__ == "__main__":
    policy = ExpensePolicy(version="EP-7 rev. 2027-03-22")
    styles = {
        "Procedural": procedural(WEEK),
        "Modular": modular(WEEK),
        "Object-oriented": object_oriented(WEEK, policy),
    }
    for name, results in styles.items():
        print(f"{name + ':':17}{show(results)}")
    print("Same answers today:", len({str(r) for r in styles.values()}) == 1)
