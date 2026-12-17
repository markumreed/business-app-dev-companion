"""Random numbers and a small simulation (Appendix A; fictional figures).

How many of 20 expense lines need a receipt (over $75) if each amount is equally
likely to be any whole number of dollars from $10 to $200? A seed makes the run
repeatable.
"""

import random

import numpy as np

random.seed(7)
first = [random.randint(10, 200) for _ in range(5)]
random.seed(7)
again = [random.randint(10, 200) for _ in range(5)]
print(first, first == again)

rng = np.random.default_rng(seed=7)
weeks = rng.integers(10, 201, size=(10_000, 20))  # 10,000 weeks of 20 lines
receipts = (weeks > 75).sum(axis=1)
print(weeks.shape, receipts[:8])
print(round(receipts.mean(), 2), np.percentile(receipts, [5, 50, 95]))
print("exact expectation:", 20 * (200 - 75) / (200 - 10 + 1))
