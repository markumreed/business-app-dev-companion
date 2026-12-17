"""Prediction item 9 (Appendix A): totals by category."""

lines = [("meals", 18), ("meals", 22), ("lodging", 189), ("meals", 15)]
totals = {}
for category, amount in lines:
    totals[category] = amount
print(totals)
