"""The error messages a business program raises most often (Appendix A)."""

from decimal import Decimal
from pathlib import Path

attempts = [
    lambda: totl,  # noqa: F821 (a misspelled name)
    lambda: Decimal("58.00") + 1.5,
    lambda: int("58.00"),
    lambda: {"meals": 1}["Meals"],
    lambda: ["X-0101"][1],
    lambda: "58.00".quantize,
    lambda: 58 / 0,
    lambda: Path("no_such_file.csv").read_text(),
    lambda: __import__("no_such_module"),
]
for attempt in attempts:
    try:
        attempt()
    except Exception as error:
        print(f"{type(error).__name__}: {error}")
