"""Values, types, and conversions (Appendix A). Data from a file or a form arrives
as text."""

from decimal import Decimal

amount_text = "189.00"
print(type(amount_text).__name__, repr(amount_text))
print(type(Decimal(amount_text)).__name__, Decimal(amount_text))
print(int("12"), float("12.5"), str(12), bool(""), bool("False"))
print(int(12.99), round(12.5), round(13.5))
print(0.1 + 0.2, Decimal("0.1") + Decimal("0.2"))
for text in ["12.5", "twelve"]:
    try:
        print(int(text))
    except ValueError as error:
        print("ValueError:", error)
