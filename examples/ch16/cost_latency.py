"""Time and tokens for every captured reply, and what the same tokens would cost at
a hosted price (captured/runs.json; the prices are hypothetical)."""

from decimal import Decimal
from statistics import median, quantiles

from captured_client import CAPTURED

# Hypothetical prices for illustration, in U.S. dollars per million tokens. Real
# prices differ by provider and model and change often: read the provider's list.
PRICE_IN, PRICE_OUT = Decimal("1.00"), Decimal("4.00")
PER_MONTH = 1000  # explanations a month: an assumption for the example

print(f"{'Model':<16}{'Median s':>9}{'95th pct s':>12}", end="")
print(f"{'Tokens in':>11}{'Tokens out':>12}")
for model in CAPTURED["models"]:
    runs = [r for r in CAPTURED["runs"] if r["model"] == model and "seconds" in r]
    seconds = [r["seconds"] for r in runs]
    slow = quantiles(seconds, n=20)[-1]  # 95 percent of replies took this long or less
    tokens_in = median(r["prompt_tokens"] for r in runs)
    tokens_out = median(r["completion_tokens"] for r in runs)
    size = CAPTURED["models"][model][0]  # parameters, as the server reported them
    row = f"{size + ' params':<16}{median(seconds):>9.2f}{slow:>12.2f}"
    print(f"{row}{tokens_in:>11.0f}{tokens_out:>12.0f}")
    cost = (Decimal(tokens_in) * PRICE_IN + Decimal(tokens_out) * PRICE_OUT) / 10**6
    month = cost * PER_MONTH
    print(f"  {PER_MONTH:,} explanations at the hypothetical prices: ${month:.2f}")
