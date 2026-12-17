"""What typed text becomes (Chapter 3).

Forms, CSV files, and terminals deliver text, never numbers. Each line converts one
piece of text and prints the result, or the name of the exception the conversion raised.
"""

from decimal import Decimal

ATTEMPTS = [
    ("Decimal", Decimal, "48.20"),
    ("Decimal", Decimal, " 48.20 "),
    ("Decimal", Decimal, "1_048.20"),
    ("Decimal", Decimal, "1,048.20"),
    ("Decimal", Decimal, "$48.20"),
    ("Decimal", Decimal, ""),
    ("int", int, "60"),
    ("int", int, "60.0"),
    ("bool", bool, "False"),
    ("bool", bool, ""),
]

for name, convert, text in ATTEMPTS:
    try:
        result = str(convert(text))
    # show any failure by its type; never do this in real code
    except Exception as error:
        result = type(error).__name__
    print(f"{name}({text!r})".ljust(22), "->", result)
