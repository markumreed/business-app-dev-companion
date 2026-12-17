"""Reading and writing CSV and JSON files (Appendix A; fictional data)."""

import csv
import json
import tempfile
from decimal import Decimal
from pathlib import Path

lines = [
    {"id": "X-0101", "category": "lodging", "amount": Decimal("189.00")},
    {"id": "X-0102", "category": "meals", "amount": Decimal("58.00")},
]

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "lines.csv"
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["id", "category", "amount"])
        writer.writeheader()
        writer.writerows(lines)
    print(path.read_text(encoding="utf-8"), end="")

    with path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    print(rows[0])
    print(sum(Decimal(row["amount"]) for row in rows))

    try:
        json.dumps(lines)
    except TypeError as error:
        print("TypeError:", error)
    text = json.dumps(lines, default=str, indent=2)
    (Path(folder) / "lines.json").write_text(text, encoding="utf-8")
    loaded = json.loads((Path(folder) / "lines.json").read_text(encoding="utf-8"))
    print(loaded[1], type(loaded[1]["amount"]).__name__)
