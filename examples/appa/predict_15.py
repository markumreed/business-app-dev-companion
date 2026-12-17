"""Prediction item 15 (Appendix A): a NumPy array and a list."""

import numpy as np

cents = np.array([18900, 5800])
print(cents * 2, [18900, 5800] * 2)
print(cents + 100, cents > 7500)
