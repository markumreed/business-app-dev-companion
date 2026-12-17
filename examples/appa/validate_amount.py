"""Input validation and exception handling (Appendix A; fictional data)."""

from decimal import Decimal, InvalidOperation


def parse_amount(text: str) -> Decimal:
    """Turn a form's text into money, or say what is wrong with it."""
    try:
        amount = Decimal(text.strip().removeprefix("$").replace(",", ""))
    except InvalidOperation:
        raise ValueError(f"not an amount: {text!r}") from None
    if not amount.is_finite():
        raise ValueError(f"not an amount: {text!r}")
    if amount <= 0:
        raise ValueError(f"amount must be more than zero: {text!r}")
    if amount != amount.quantize(Decimal("0.01")):
        raise ValueError(f"more than two decimal places: {text!r}")
    return amount.quantize(Decimal("0.01"))


if __name__ == "__main__":
    checked = 0
    for entry in ["$1,189.00", " 58 ", "58.005", "-12.00", "fifty", "NaN"]:
        try:
            amount = parse_amount(entry)
        except ValueError as error:
            print("rejected:", error)
        else:
            print("accepted:", amount)
        finally:
            checked += 1
    print(checked, "entries checked")
