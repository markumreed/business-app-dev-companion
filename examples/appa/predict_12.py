"""Prediction item 12 (Appendix A): try, except, else, and finally."""

from decimal import Decimal, InvalidOperation

for text in ["58.00", "fifty"]:
    try:
        value = Decimal(text)
    except InvalidOperation:
        print("bad", text)
    else:
        print("ok", value)
    finally:
        print("done", text)
