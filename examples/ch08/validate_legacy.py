"""Check last month's spreadsheet export before loading it (fictional data)."""

from pathlib import Path

from csv_io import duplicates, problems_in, read_rows

DATASETS = Path(__file__).resolve().parents[2] / "datasets"

known = {row["employee_id"] for row in read_rows(DATASETS / "employees.csv")}
rows = read_rows(Path("legacy_export.csv"))
clean = 0
for row in rows:
    problems = problems_in(row, known)
    clean += not problems
    for problem in problems:
        print(f"{row['expense_id']}: {problem}")
for problem in duplicates(rows):
    print(problem)
print(f"{clean} of {len(rows)} rows pass the row checks")
