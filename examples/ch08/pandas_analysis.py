"""Analyze stored expense records with pandas (Kestrel Ridge Outfitters, fictional)."""

from decimal import Decimal
from pathlib import Path

import pandas as pd
from expense_db import connect, from_cents, load_datasets

DATASETS = Path(__file__).resolve().parents[2] / "datasets"

# The pitfall: read_csv guesses that amount, tax, and tip are floating-point numbers.
raw = pd.read_csv(DATASETS / "expenses.csv")
usd = raw[raw["currency"] == "USD"]  # filter: keep the rows where the condition is True
float_totals = (usd["amount"] + usd["tax"] + usd["tip"]).groupby(usd["category"]).sum()

# The fix: read the database's whole cents, and make a Decimal only to show the result.
con = connect(":memory:")
load_datasets(con, DATASETS)
lines = pd.read_sql_query(
    "SELECT employee_id, category, currency, amount_cents + tax_cents "
    "+ tip_cents AS cents "
    "FROM expenses",
    con,
)
usd_lines = lines[lines["currency"] == "USD"]
cent_totals = usd_lines.groupby("category")["cents"].sum().sort_values(ascending=False)

print(f"{'USD, by category':<22}{'float total':>20}{'exact total':>13}  same?")
for category, cents in cent_totals.items():
    exact = from_cents(int(cents))
    as_float = float(float_totals[category])
    print(
        f"{category:<22}{as_float!r:>20}{exact:>13}  {Decimal(repr(as_float)) == exact}"
    )

# Join, group, and sort: which three employees spent the most in USD?
employees = pd.read_sql_query("SELECT employee_id, name FROM employees", con)
by_person = usd_lines.merge(employees, on="employee_id").groupby("name")["cents"].sum()
print("Largest USD spenders:")
for name, cents in by_person.nlargest(3).items():
    print(f"  {name:<18}{from_cents(int(cents)):>9}")
