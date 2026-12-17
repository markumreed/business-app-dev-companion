"""Kestrel Ridge's estimates for the value analysis (fictional), July 12-16, 2027.

Each uncertain quantity is a three-point estimate (lowest, most likely, highest) with
the person who gave it. Money is Decimal dollars; times are minutes or hours; adoption
is a share of reports. The three options are described in the same terms, so the
cost model and the simulation compare like with like.
"""

from dataclasses import dataclass, field
from decimal import Decimal

REPORTS_PER_YEAR = 7_200  # about 600 a month (Chapter 1)
YEARS = 3  # from the rollout decision, September 30, 2027 (Renée Okafor)

# Loaded cost of an hour: pay, benefits, and overhead (Renée Okafor, July 12).
RATE = {
    "accounts payable": Decimal("41.00"),
    "approver": Decimal("68.00"),
    "developer": Decimal("72.00"),
    "IT operations": Decimal("66.00"),
    "employee": Decimal("38.00"),
}


@dataclass(frozen=True)
class Range:
    low: float
    likely: float
    high: float

    def __post_init__(self) -> None:
        if not self.low <= self.likely <= self.high:
            raise ValueError(f"not low <= likely <= high: {self}")


def fixed(value: float) -> Range:
    return Range(value, value, value)


ADOPTION = Range(0.55, 0.85, 0.98)  # share of reports entered in the app (Sam)

# Minutes saved for each report entered in the application.
CHASING = Range(1.0, 1.6, 2.0)  # AP: approvals and receipts by email (Marcus)
KEYING = Range(2.5, 3.8, 4.5)  # AP: typing lines; needs the export, US-4 (Marcus)
APPROVING = Range(0.5, 1.5, 3.0)  # an approver's time on a report (Aisha)


@dataclass(frozen=True)
class Cost:
    name: str
    yearly: bool
    dollars: Decimal = Decimal("0")  # cash: a price, a quote, a purchase
    hours: Range = fixed(0)  # staff time, valued at the rate below
    rate: str = "developer"


@dataclass(frozen=True)
class Benefit:
    name: str
    minutes: Range  # saved per report entered in the application
    rate: str


@dataclass(frozen=True)
class Option:
    name: str
    costs: list[Cost] = field(default_factory=list)
    benefits: list[Benefit] = field(default_factory=list)


TRAINING = Cost(
    "Training hours: 420 people, 20 minutes", False, hours=fixed(140), rate="employee"
)
SIGN_IN = Cost("Company sign-in hours (Hollis)", False, hours=Range(60, 80, 120))
RUNNING = [
    Cost("Maintenance hours a year (Kofi)", True, hours=Range(120, 200, 360)),
    Cost(
        "Operations hours a year (Hollis)",
        True,
        hours=Range(40, 60, 100),
        rate="IT operations",
    ),
    Cost("Server share and backups a year (Hollis)", True, dollars=Decimal("1800")),
    Cost("Model server, bought once (Hollis)", False, dollars=Decimal("5400")),
    Cost("Model server power a year (Hollis)", True, dollars=Decimal("420")),
]
SAVINGS = [
    Benefit("AP minutes saved: chasing (Marcus)", CHASING, "accounts payable"),
    Benefit("Approver minutes saved (Aisha)", APPROVING, "approver"),
]
KEYING_SAVED = Benefit("AP minutes saved: keying (Marcus)", KEYING, "accounts payable")

BUILD = Option(
    "Keep building, with the export",
    [
        Cost("Export file hours, US-4 (Kofi)", False, hours=Range(24, 40, 64)),
        SIGN_IN,
        TRAINING,
    ]
    + RUNNING,
    SAVINGS + [KEYING_SAVED],
)
AS_IS = Option("v1.7 as it is, no export", [SIGN_IN, TRAINING] + RUNNING, SAVINGS)
BUY = Option(  # the lower of two quotes, reviewed July 15
    "Buy Product P",
    [
        Cost("Implementation fee", False, dollars=Decimal("12000")),
        Cost(
            "Subscription a year: 420 users at $8.50 a month",
            True,
            dollars=Decimal("42840"),
        ),
        Cost(
            "Hours to map its file to the accounting system",
            False,
            hours=Range(24, 32, 48),
        ),
        Cost("Data review hours (Elena)", False, hours=fixed(16), rate="approver"),
        Cost(
            "Administration hours a year (Hollis)",
            True,
            hours=Range(30, 40, 60),
            rate="IT operations",
        ),
        TRAINING,
    ],
    SAVINGS + [KEYING_SAVED],
)
NOTHING = Option("Change nothing")
OPTIONS = [BUILD, AS_IS, BUY, NOTHING]

PILOT = Option(  # field sales, eight weeks from August 2 (Sam)
    "The pilot: 35 people, eight weeks",
    [
        Cost(
            "Training hours: 35 people, 20 minutes",
            False,
            hours=fixed(35 * 20 / 60),
            rate="employee",
        ),
        Cost("Training sessions (the reader)", False, hours=fixed(4)),
        Cost("Support channel, two weeks (the reader)", False, hours=fixed(20)),
        Cost("Operations (Hollis)", False, hours=fixed(16), rate="IT operations"),
        Cost(
            "Timing AP's minutes (Marcus)",
            False,
            hours=fixed(8),
            rate="accounts payable",
        ),
        Cost("Weekly approval checks (Elena)", False, hours=fixed(8), rate="approver"),
        Cost(
            "Timing approvals; sampling explanations (Aisha)",
            False,
            hours=fixed(10),
            rate="approver",
        ),
    ],
)

SUNK = Decimal("79200")  # about 1,100 hours since March: spent, whatever is decided
