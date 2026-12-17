"""Generate the fictional bank's exchange rates used in Chapter 11
(U.S. dollars per unit).

The rates are synthetic: a seeded random walk, not real market data. Rerun to reproduce
bank_rates.json exactly.
"""

import json
import random
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

START, END = date(2027, 1, 1), date(2027, 4, 30)
OPENING = {"CAD": Decimal("0.7150"), "EUR": Decimal("1.0850")}
STEP = Decimal("0.0001")


def walk(rng: random.Random, opening: Decimal) -> dict[str, str]:
    rates, rate, day = {}, opening, START
    while day <= END:
        rates[day.isoformat()] = str(rate)
        rate += rng.randint(-15, 15) * STEP
        day += timedelta(days=1)
    return rates


if __name__ == "__main__":
    rng = random.Random(2027)
    table = {currency: walk(rng, opening) for currency, opening in OPENING.items()}
    out = Path(__file__).with_name("bank_rates.json")
    out.write_text(json.dumps(table, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out.name}: {sum(len(v) for v in table.values())} rates")
