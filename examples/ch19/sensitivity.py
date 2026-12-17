"""Which estimate moves the answer most? A sensitivity analysis (fictional case).

Each estimate in turn is set to its lowest and then its highest value while every
other estimate stays at its most likely value, and the three-year net value of
keeping the application, with the export, is computed again with costs.py.
"""

from dataclasses import replace
from decimal import Decimal

from costs import dollars, likely, totals
from estimates import ADOPTION, BUILD, Option, fixed


def net(option: Option, adoption: float = ADOPTION.likely) -> Decimal:
    return totals(option, likely(adoption)).net


def with_hours(option: Option, i: int, hours: float) -> Option:
    costs = list(option.costs)
    costs[i] = replace(costs[i], hours=fixed(hours))
    return replace(option, costs=costs)


def with_minutes(option: Option, i: int, minutes: float) -> Option:
    benefits = list(option.benefits)
    benefits[i] = replace(benefits[i], minutes=fixed(minutes))
    return replace(option, benefits=benefits)


def swings(option: Option) -> list[tuple[str, Decimal, Decimal]]:
    """(estimate, net at its low, net at its high), the largest swing first."""
    rows = [
        (
            "Adoption: share of reports (Sam)",
            net(option, ADOPTION.low),
            net(option, ADOPTION.high),
        ),
    ]
    for i, item in enumerate(option.costs):
        low, high = item.hours.low, item.hours.high
        if low != high:
            rows.append(
                (
                    item.name,
                    net(with_hours(option, i, low)),
                    net(with_hours(option, i, high)),
                )
            )
    for i, saving in enumerate(option.benefits):
        low, high = saving.minutes.low, saving.minutes.high
        rows.append(
            (
                saving.name,
                net(with_minutes(option, i, low)),
                net(with_minutes(option, i, high)),
            )
        )
    return sorted(rows, key=lambda row: abs(row[2] - row[1]), reverse=True)


def main() -> None:
    print(f"{BUILD.name}: three-year net value, most likely {dollars(net(BUILD))}")
    print(
        f"{'Estimate, set to its low and then its high':42} {'Low':>9} {'High':>9}"
        f" {'Swing':>8}"
    )
    for name, low, high in swings(BUILD):
        swing = dollars(abs(high - low))
        print(f"{name:42} {dollars(low):>9} {dollars(high):>9} {swing:>8}")


if __name__ == "__main__":
    main()
