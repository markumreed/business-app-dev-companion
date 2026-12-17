"""Spending by category, as a bar chart (Appendix A; the book's synthetic data).

Totals are added up in cents; dollars are used only to place the bars.
"""

import csv
from decimal import Decimal
from pathlib import Path

import matplotlib.pyplot as plt

DATA = Path(__file__).resolve().parents[2] / "datasets" / "expenses.csv"
FIGURE = Path("figures/spending-by-category.png")


def totals() -> dict[str, int]:
    """Cents spent in each category, largest first."""
    cents: dict[str, int] = {}
    with DATA.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            amount = int(Decimal(row["amount"]) * 100)
            cents[row["category"]] = cents.get(row["category"], 0) + amount
    return dict(sorted(cents.items(), key=lambda item: item[1], reverse=True))


def draw(path: Path = FIGURE) -> None:
    spent = totals()
    names = list(spent)[::-1]  # barh draws from the bottom up
    dollars = [spent[name] / 100 for name in names]
    fig, ax = plt.subplots(figsize=(6.5, 2.8), layout="constrained")
    ax.barh(names, dollars, color="0.45")
    for y, value in enumerate(dollars):
        ax.text(value + 300, y, f"${value:,.0f}", va="center")
    ax.set_xlim(0, max(dollars) * 1.18)
    ax.set_xlabel("Total spent, January–March 2027 (dollars)")
    ax.spines[["top", "right"]].set_visible(False)
    path.parent.mkdir(exist_ok=True)
    fig.savefig(path, dpi=200, metadata={"Software": None})
    plt.close(fig)


if __name__ == "__main__":
    for name, cents in totals().items():
        print(f"{name:<22}{Decimal(cents) / 100:>10,.2f}")
    draw()
    print(f"saved {FIGURE}")
