"""Prediction item 5 (Appendix A): a while loop."""

balance = 100
days = 0
while balance > 0:
    balance -= 30
    days += 1
print(days, balance)
