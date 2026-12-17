"""A Monte Carlo simulation of each option's three-year net value (fictional case).

Every uncertain estimate is drawn from a triangular distribution between its lowest
and highest values, peaking at the most likely one; each trial uses one draw of every
estimate. Money is whole cents in int64, so sums are exact; times and shares are
floats, and each product is rounded to the cent, as costs.py rounds with Decimal.
"""

from decimal import Decimal

import numpy as np
from costs import likely, totals
from estimates import ADOPTION, OPTIONS, RATE, REPORTS_PER_YEAR, YEARS, Option, Range

SEED, TRIALS = 20270714, 20_000


def draw(rng: np.random.Generator, estimate: Range, trials: int) -> np.ndarray:
    if estimate.low == estimate.high:  # a known value, not an estimate
        return np.full(trials, estimate.low)
    return rng.triangular(estimate.low, estimate.likely, estimate.high, trials)


def cents(dollars: Decimal) -> int:
    return int(dollars * 100)


def net_value(option: Option, rng: np.random.Generator, trials: int) -> np.ndarray:
    """Benefit minus cost over YEARS, in cents, one value per trial."""
    net = np.zeros(trials, dtype=np.int64)
    for item in option.costs:
        times = YEARS if item.yearly else 1
        hours = draw(rng, item.hours, trials)
        staff = np.rint(hours * cents(RATE[item.rate])).astype(np.int64)
        net -= (cents(item.dollars) + staff) * times
    if option.benefits:
        reports = REPORTS_PER_YEAR * YEARS * draw(rng, ADOPTION, trials)
        for saving in option.benefits:
            hours = draw(rng, saving.minutes, trials) * reports / 60
            net += np.rint(hours * cents(RATE[saving.rate])).astype(np.int64)
    return net


def simulate(seed: int = SEED, trials: int = TRIALS) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    return {option.name: net_value(option, rng, trials) for option in OPTIONS}


def dollars(amount_in_cents: int) -> str:
    rounded = round(Decimal(int(amount_in_cents)) / 100, -3)  # to the nearest $1,000
    return f"${rounded:,.0f}" if rounded >= 0 else f"-${-rounded:,.0f}"


def main() -> None:
    results = simulate()
    print(f"{TRIALS:,} trials, seed {SEED} (fictional estimates)")
    print(f"{'':30} {'P10':>9} {'P50':>9} {'P90':>9} {'Loss':>5} {'Point':>6}")
    for option in OPTIONS:
        net = results[option.name]
        p10, p50, p90 = np.percentile(net, [10, 50, 90], method="lower")
        loss = np.mean(net < 0)  # the share of trials that lose money
        point = totals(option, likely(ADOPTION.likely)).net  # costs.py's estimate
        reached = np.mean(net >= cents(point))
        print(
            f"{option.name:30} {dollars(p10):>9} {dollars(p50):>9} {dollars(p90):>9}"
            f" {loss:>5.0%} {reached:>6.0%}"
        )


if __name__ == "__main__":
    main()
