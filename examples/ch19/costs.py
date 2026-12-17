"""Three years of each option at its most likely values (fictional case).

A point estimate: one number per option, in Decimal dollars. Costs already spent are
sunk and left out, because no option can change them. Staff time is valued at its
loaded cost; the cash column shows how much of the cost is money actually paid out.
"""

from dataclasses import dataclass
from decimal import Decimal

from estimates import (
    ADOPTION,
    OPTIONS,
    PILOT,
    RATE,
    REPORTS_PER_YEAR,
    SUNK,
    YEARS,
    Option,
)

CENT = Decimal("0.01")


def likely(value: float) -> Decimal:
    return Decimal(str(value))


@dataclass(frozen=True)
class Totals:
    cost: Decimal
    cash: Decimal
    benefit: Decimal

    @property
    def net(self) -> Decimal:
        return self.benefit - self.cost

    @property
    def roi(self) -> Decimal | None:  # net benefit for each dollar of cost
        return self.net / self.cost if self.cost else None


def totals(option: Option, adoption: Decimal) -> Totals:
    cost = cash = benefit = Decimal("0")
    for item in option.costs:
        times = YEARS if item.yearly else 1
        staff = likely(item.hours.likely) * RATE[item.rate]
        cost += (item.dollars + staff) * times
        cash += item.dollars * times
    reports = REPORTS_PER_YEAR * adoption * YEARS
    for saving in option.benefits:
        hours = likely(saving.minutes.likely) * reports / 60
        benefit += hours * RATE[saving.rate]
    return Totals(cost.quantize(CENT), cash.quantize(CENT), benefit.quantize(CENT))


def dollars(amount: Decimal) -> str:
    return f"${amount:,.0f}" if amount >= 0 else f"-${-amount:,.0f}"


def main() -> None:
    print(f"{YEARS} years, most likely values (fictional estimates, July 2027)")
    print(f"{'':30} {'Cost':>9} {'Cash':>9} {'Benefit':>9} {'Net':>9} {'ROI':>5}")
    for option in OPTIONS:
        t = totals(option, likely(ADOPTION.likely))
        roi = f"{t.roi:.0%}" if t.roi is not None else "-"
        print(
            f"{option.name:30} {dollars(t.cost):>9} {dollars(t.cash):>9}"
            f" {dollars(t.benefit):>9} {dollars(t.net):>9} {roi:>5}"
        )
    print(f"Not counted: {dollars(SUNK)} already spent (sunk)")
    pilot = totals(PILOT, Decimal("0"))
    print(
        f"{PILOT.name}: {dollars(pilot.cost)} of staff time, {dollars(pilot.cash)} cash"
    )


if __name__ == "__main__":
    main()
