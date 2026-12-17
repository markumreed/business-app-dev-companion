"""Reduce the night's feed to the smallest input that still shows each failure
(delta debugging).

Each failure is judged by an oracle, never by comparing with another version:
  D-1  a line of $500.00 or more in U.S. dollars that needs no approval (A1; rule 7.7)
  D-2  a line recorded at a total other than what the card was charged
       (feed v2 specification)
"""

from decimal import Decimal

from runs import feed_rows, run_night

LIMIT = Decimal("500.00")  # every cardholder in the feed is an employee (A1)
ORACLES = {
    "D-1": lambda r: "usd" in r and Decimal(r["usd"]) >= LIMIT and not r["approval"],
    "D-2": lambda r: "total" in r and r["total"] != r["charged"],
}


def fails(rows: list[str], oracle) -> bool:
    charged = {row.split(",")[0]: f"{Decimal(row.split(',')[4]):.2f}" for row in rows}
    return any(
        oracle({**r, "charged": charged[r["ref"]]}) for r in run_night("before", rows)
    )


def reduce(rows: list[str], oracle) -> tuple[list[str], int]:
    """Split the input into n parts; keep any part or complement that still fails."""
    runs, n = 0, 2
    while len(rows) >= 2:
        size = -(-len(rows) // n)  # ceiling division
        parts = [rows[i : i + size] for i in range(0, len(rows), size)]
        candidates = parts + [[r for r in rows if r not in part] for part in parts]
        for candidate in candidates:
            runs += 1
            if fails(candidate, oracle):
                rows, n = candidate, 2 if candidate in parts else max(n - 1, 2)
                break
        else:
            if n >= len(rows):
                break
            n = min(2 * n, len(rows))
    return rows, runs


everything = feed_rows()
for defect, oracle in ORACLES.items():
    assert fails(everything, oracle), f"{defect} must fail on the whole feed first"
    smallest, runs = reduce(everything, oracle)
    print(
        f"{defect}: {len(everything)} transactions reduced to "
        f"{len(smallest)} in {runs} runs"
    )
    for row in smallest:
        print(row)
