"""NumPy arrays and pandas DataFrames (Appendix A; the book's synthetic data).

Money is held as whole cents (int64), never as float dollars.
"""

from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd

cents = np.array([18900, 5800, 50000, 51240], dtype=np.int64)  # Jun's first four lines
print(cents.dtype, cents.shape, cents.sum(), cents.max())
print(cents > 7500, cents[cents > 7500])
print(cents * 2, (cents // 100).tolist())

DATA = Path(__file__).resolve().parents[2] / "datasets"
expenses = pd.read_csv(DATA / "expenses.csv", dtype={"amount": str})
employees = pd.read_csv(DATA / "employees.csv")
expenses["cents"] = expenses["amount"].map(lambda text: int(Decimal(text) * 100))
print(expenses.shape, expenses["amount"].dtype, expenses["cents"].dtype)

over = expenses[expenses["cents"] > 7500]
print(len(over), "of", len(expenses), "lines are over $75")
print(over[["expense_id", "category", "amount"]].head(3).to_string(index=False))

lines = expenses.merge(employees, on="employee_id")
by_region = lines.groupby("region")["cents"].agg(["count", "sum"]).reset_index()
print(by_region.to_string(index=False))
