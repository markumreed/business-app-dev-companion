"""What @dataclass writes for you, and what frozen=True prevents (Appendix B)."""

import textwrap
from dataclasses import FrozenInstanceError, dataclass, field
from decimal import Decimal

from line import ExpenseLine

hotel = ExpenseLine("X-0101", "lodging", Decimal("189.00"))
print(textwrap.fill(repr(hotel), 80, subsequent_indent="    "))
print(hotel.total_paid, hotel == ExpenseLine("X-0101", "lodging", Decimal("189.00")))
try:
    hotel.amount = Decimal("1.00")
except FrozenInstanceError as error:
    print("FrozenInstanceError:", error)

try:

    @dataclass
    class Claim:
        lines: list = []

except ValueError as error:
    print(type(error).__name__)
    print(error)


@dataclass
class Claim:
    lines: list[ExpenseLine] = field(default_factory=list)


first, second = Claim(), Claim()
first.lines.append(hotel)
print(len(first.lines), len(second.lines))
