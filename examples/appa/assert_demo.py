"""assert checks what a test expects, never what a business rule requires
(Appendix A; fictional data)."""

import subprocess
import sys
from decimal import Decimal


def total_paid(amount: Decimal, tax: Decimal, tip: Decimal) -> Decimal:
    return amount + tax + tip


assert total_paid(Decimal("470.00"), Decimal(0), Decimal("40.00")) == Decimal("510.00")
print("the assertion held")

try:
    assert total_paid(Decimal("1"), Decimal("0"), Decimal("0")) == 2, "expected 2"
except AssertionError as error:
    print("AssertionError:", error)

check = "assert 600 < 500, 'over the limit'; print('ran past the assert')"
for flags in ([], ["-O"]):
    result = subprocess.run(
        [sys.executable, *flags, "-c", check], capture_output=True, text=True
    )
    shown = result.stdout or result.stderr.splitlines()[-1]
    print(" ".join(["python", *flags]), "->", shown.strip())
