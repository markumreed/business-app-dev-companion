"""Extend the fictional bank's exchange rates through May 2027 (U.S. dollars per unit).

Synthetic, like Chapter 11's: each currency's random walk continues from its April 30
rate with its own seeded generator, so every January-April rate stays exactly as it was.
Rerun to reproduce bank_rates.json.
"""

import json
import random
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).parent
EARLIER = HERE.parent / "ch11" / "bank_rates.json"
STEP = Decimal("0.0001")


def extend(rates: dict[str, str], seed: int, through: date) -> dict[str, str]:
    rng = random.Random(seed)
    day = date.fromisoformat(max(rates))
    rate = Decimal(rates[day.isoformat()])
    extended = dict(rates)
    while day < through:
        day += timedelta(days=1)
        rate += rng.randint(-15, 15) * STEP
        extended[day.isoformat()] = str(rate)
    return extended


if __name__ == "__main__":
    table = json.loads(EARLIER.read_text(encoding="utf-8"))
    seeds = {"CAD": 202705, "EUR": 202706}
    table = {
        cur: extend(rates, seeds[cur], date(2027, 5, 31))
        for cur, rates in table.items()
    }
    out = HERE / "bank_rates.json"
    out.write_text(json.dumps(table, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out.name}: {sum(len(v) for v in table.values())} rates")
