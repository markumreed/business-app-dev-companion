"""Ask business questions of the stored records with SQL (Kestrel Ridge, fictional)."""

from pathlib import Path

from expense_db import connect, from_cents, load_datasets, to_cents
from expense_model import ExpensePolicy

DATASETS = Path(__file__).resolve().parents[2] / "datasets"
POLICY = ExpensePolicy(version="EP-7 rev. 2027-03-22")
TOTAL = "x.amount_cents + x.tax_cents + x.tip_cents"

con = connect(":memory:")
load_datasets(con, DATASETS)

print("USD lines by category")
for category, lines, cents in con.execute(f"""
        SELECT x.category, COUNT(*), SUM({TOTAL}) FROM expenses AS x
        WHERE x.currency = 'USD'
        GROUP BY x.category ORDER BY SUM({TOTAL}) DESC"""):
    print(f"  {category:<22}{lines:>4} lines {from_cents(cents):>10}")


def needing_approval(policy: ExpensePolicy) -> list[tuple]:
    # The limit comes from the policy object. The >= repeats rule 7.2's boundary in SQL,
    # so a test checks that this query and policy.requires_approval always agree.
    return con.execute(
        f"""
        SELECT x.expense_id, e.name, m.name, {TOTAL} FROM expenses AS x
        JOIN employees AS e ON e.employee_id = x.employee_id
        JOIN employees AS m ON m.employee_id = e.manager_id
        WHERE x.currency = 'USD' AND {TOTAL} >= ?
        ORDER BY {TOTAL}""",
        (to_cents(policy.approval_limit),),
    ).fetchall()


if __name__ == "__main__":
    rows = needing_approval(POLICY)
    print(f"USD lines needing approval under {POLICY.version}: {len(rows)}")
    for expense_id, employee, manager, cents in rows[:4]:
        print(
            f"  {expense_id}  {from_cents(cents):>7}  "
            f"{employee:<16} approver: {manager}"
        )
    print("  ...")
