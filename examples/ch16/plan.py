"""The test plan for EP-7's decisions (Kestrel Ridge Outfitters, fictional).
v1.3 adds X-04 to X-06.

Each case names its rule, the technique that chose it, the outcome it expects, and
its oracle: where the expected outcome comes from. No expected outcome came from
running the application. E-117 Mei Chen is an employee reporting to Aisha Rahman
(E-103); E-102 Lucia Ferreira is the regional director; E-108 Hollis Grant is a
manager with no manager on record.
"""

from dataclasses import dataclass
from datetime import date

APR_12, APR_14, APR_15 = date(2027, 4, 12), date(2027, 4, 14), date(2027, 4, 15)
JUN_30, JUL_1, JUL_6 = date(2027, 6, 30), date(2027, 7, 1), date(2027, 7, 6)
MAY_6, MAY_7 = date(2027, 5, 6), date(2027, 5, 7)
MEI, LUCIA, CLIENT = "E-117", "E-102", "client_entertainment"


@dataclass(frozen=True)
class Case:
    case_id: str
    technique: str  # partition, boundary, or scenario
    who: str
    day: date
    category: str
    amount: str
    expected: str  # total in U.S. dollars; approval; receipt. Or "refused: <reason>".
    oracle: str
    currency: str = "USD"
    tax: str = "0.00"
    tip: str = "0.00"


# fmt: off
PLAN = [
    # Rule 7.2, approval, before CR-12: an employee's line, at and around $500.00
    Case("A-01", "partition", MEI, APR_12, "supplies", "120.00",
         "120.00 USD; no approval; receipt", "A1, Mar 17"),
    Case("A-02", "boundary", MEI, APR_12, "lodging", "499.99",
         "499.99 USD; no approval; receipt", "A1, Mar 17"),
    Case("A-03", "boundary", MEI, APR_12, "lodging", "500.00",
         "500.00 USD; approval E-103; receipt", "A1, Mar 17"),
    Case("A-04", "boundary", MEI, APR_12, "lodging", "500.01",
         "500.01 USD; approval E-103; receipt", "A1, Mar 17"),
    Case("A-05", "partition", MEI, APR_12, "lodging", "460.00",
         "500.00 USD; approval E-103; receipt", "A3, Mar 17 (tax counts)", tax="40.00"),
    Case("A-06", "partition", MEI, APR_12, CLIENT, "450.00",
         "500.00 USD; approval E-103; receipt", "A3, Mar 17 (tip counts)",
         tax="36.00", tip="14.00"),
    Case("A-07", "partition", LUCIA, APR_12, "lodging", "499.99",
         "499.99 USD; no approval; receipt", "A1, Mar 17"),
    Case("A-08", "partition", LUCIA, APR_12, "lodging", "500.00",
         "refused: no approver on record for E-102", "A10 from Jul 1 only, Apr 28"),
    Case("A-09", "partition", "E-108", JUL_6, "lodging", "600.00",
         "refused: no approver on record for E-108", "No approver, paper: May 7"),
    # CR-12, in force from July 1 (by expense date)
    Case("C-01", "partition", MEI, JUL_6, "lodging", "500.00",
         "500.00 USD; approval E-103; receipt", "CR-12(a), Apr 30"),
    Case("C-02", "boundary", LUCIA, JUL_6, "lodging", "749.99",
         "749.99 USD; no approval; receipt", "CR-12(a), Apr 30"),
    Case("C-03", "boundary", LUCIA, JUL_6, "lodging", "750.00",
         "750.00 USD; approval E-101; receipt", "CR-12(a), Apr 30; A10, Apr 28"),
    Case("C-04", "boundary", LUCIA, JUL_6, "lodging", "750.01",
         "750.01 USD; approval E-101; receipt", "CR-12(a), Apr 30; A10, Apr 28"),
    Case("C-05", "boundary", MEI, JUL_6, CLIENT, "0.01",
         "0.01 USD; approval E-103; no receipt", "CR-12(b), Apr 30"),
    Case("C-06", "boundary", MEI, JUN_30, CLIENT, "40.00",
         "40.00 USD; no approval; no receipt", "Effective date, Apr 28"),
    Case("C-07", "boundary", MEI, JUL_1, CLIENT, "40.00",
         "40.00 USD; approval E-103; no receipt", "Effective date, Apr 28"),
    Case("C-08", "partition", LUCIA, JUL_6, CLIENT, "40.00",
         "40.00 USD; approval E-101; no receipt", "CR-12(b), Apr 30; A10, Apr 28"),
    # Rule 7.3, receipts: strictly over $75.00, on the converted total
    Case("R-01", "boundary", MEI, APR_12, "meals", "75.00",
         "75.00 USD; no approval; no receipt", "A4, Mar 22"),
    Case("R-02", "boundary", MEI, APR_12, "meals", "75.01",
         "75.01 USD; no approval; receipt", "A4, Mar 22"),
    Case("R-03", "boundary", MEI, APR_15, "meals", "104.96",
         "75.00 USD; no approval; no receipt", "A4, Mar 22; A6, Apr 21",
         currency="CAD"),
    Case("R-04", "boundary", MEI, APR_15, "meals", "104.97",
         "75.01 USD; no approval; receipt", "A4, Mar 22; A6, Apr 21", currency="CAD"),
    # Rule 7.7, conversion: the bank's rate for the expense date; the
    # total rounds half up
    Case("X-01", "scenario", MEI, APR_15, "lodging", "642.20",
         "500.22 USD; approval E-103; receipt", "A6, Apr 21 (Mei's hotel)",
         currency="CAD", tax="57.80"),
    Case("X-02", "boundary", MEI, APR_12, "meals", "50.00",
         "35.65 USD; no approval; no receipt", "Rounding, Apr 21-23", currency="CAD"),
    Case("X-03", "partition", MEI, APR_14, "meals", "50.00",
         "53.77 USD; no approval; no receipt", "A6, Apr 21; rounding", currency="EUR"),
    # v1.3 (Chapter 14): conversion decides which side of a limit a line falls on (D-1)
    Case("X-04", "boundary", MEI, MAY_6, "lodging", "466.64",
         "500.00 USD; approval E-103; receipt", "A1, Mar 17; A6, Apr 21",
         currency="EUR"),
    Case("X-05", "boundary", MEI, MAY_6, "lodging", "466.63",
         "499.99 USD; no approval; receipt", "A1, Mar 17; A6, Apr 21", currency="EUR"),
    Case("X-06", "partition", MEI, MAY_7, "lodging", "612.40",
         "434.87 USD; no approval; receipt", "A1, Mar 17; A6, Apr 21", currency="CAD"),
    # Lines no revision of EP-7 covers
    Case("V-01", "boundary", MEI, date(2026, 12, 31), "meals", "9.00",
         "refused: no revision of EP-7 is in effect on 2026-12-31",
         "No policy: Apr 13, 28"),
]
# fmt: on


def outcome(submission) -> str:
    """The observed outcome, in the plan's words."""
    approval = (
        f"approval {submission.request.approver_id}"
        if submission.request
        else "no approval"
    )
    receipt = "receipt" if submission.receipt_required else "no receipt"
    return f"{submission.total_usd} USD; {approval}; {receipt}"
