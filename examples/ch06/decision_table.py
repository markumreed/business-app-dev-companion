"""EP-7.2 and 7.3 as one decision table (Kestrel Ridge Outfitters,
fictional), with a checker.

Each rule is an interval of the line total and the two outputs it produces. Hit policy:
Unique (exactly one rule must match every possible input), as in DMN's default.
"""

from decimal import Decimal

# (rule id, low, low included?, high, high included?, needs approval, needs receipt)
# A high of None means no upper limit.
EP7_TABLE = [
    ("R1", Decimal("0.00"), True, Decimal("75.00"), True, False, False),
    ("R2", Decimal("75.00"), False, Decimal("500.00"), False, False, True),
    ("R3", Decimal("500.00"), True, None, False, True, True),
]

BOUNDARY_POINTS = [
    Decimal(v)
    for v in (
        "0.00",
        "74.99",
        "75.00",
        "75.01",
        "499.99",
        "500.00",
        "500.01",
        "9999.99",
    )
]


def matches(rule: tuple, total: Decimal) -> bool:
    _, low, low_in, high, high_in, _, _ = rule
    above_low = total >= low if low_in else total > low
    below_high = high is None or (total <= high if high_in else total < high)
    return above_low and below_high


def decide(table: list[tuple], total: Decimal) -> tuple[bool, bool]:
    """(needs approval, needs receipt); refuses to guess if the table is ambiguous."""
    hits = [rule for rule in table if matches(rule, total)]
    if len(hits) != 1:
        raise ValueError(
            f"{len(hits)} rules match {total}; the table violates the Unique hit policy"
        )
    return hits[0][5], hits[0][6]


def check_table(table: list[tuple], points: list[Decimal]) -> list[str]:
    """Every test point matched by no rule (a gap) or by more than one (an overlap)."""
    problems = []
    for total in points:
        hits = [rule[0] for rule in table if matches(rule, total)]
        if not hits:
            problems.append(f"{total}: gap, no rule matches")
        elif len(hits) > 1:
            problems.append(f"{total}: overlap, rules {', '.join(hits)} all match")
    return problems
