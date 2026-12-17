"""Prediction item 3 (Appendix A): a default that replaces a real value."""

settings = {"receipt_limit": 0}  # 0 here means: every line needs a receipt
limit = settings.get("receipt_limit") or 75
print(limit)
