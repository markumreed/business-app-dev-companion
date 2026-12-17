"""Prediction item 11 (Appendix A): scope."""

limit = 75


def raise_limit():
    limit = 100
    return limit


print(raise_limit(), limit)
