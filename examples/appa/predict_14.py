"""Prediction item 14 (Appendix A): what counts as true."""

for value in [0, "0", [], [0], None, "False", 0.0]:
    print(repr(value), bool(value))
