# Datasets (synthetic, fictional)

`employees.csv` (30 rows) and `expenses.csv` (200 rows) describe Kestrel Ridge Outfitters, a
**fictional** company. Every name, amount, and date is invented by `make_datasets.py`, which is
seeded and writes the same files every time.

Some lines are planted deliberately so that later chapters can test boundaries:

| Line | Planted value |
| :--- | :--- |
| X-1017 | Total of 499.99 |
| X-1042 | Total of 500.00 (462.13 + 37.87 tax) |
| X-1063 | Total of 500.01 |
| X-1088 | Total of 75.00 |
| X-1101 | Total of 75.01 |
| X-1005, X-1006, X-1007 | Submitted 59, 60, and 61 days after the expense date |

**Money:** plain decimal text with two places, such as `462.13`.

**Dates:** ISO 8601 (`YYYY-MM-DD`).

**Booleans:** `true` or `false`.
