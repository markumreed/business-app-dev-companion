"""Charts for leadership's meeting on July 29, 2027 (fictional case).

draw_options: each option's three-year net value as a range, from Chapter 19's
simulation itself, so no figure is typed twice. draw_dashboard: the pilot's four
measures, each with its baseline and target, as leadership will see them each Monday.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ANALYSIS = Path(__file__).resolve().parent.parent / "ch19"
OPTIONS = Path("figures/options.png")
DASHBOARD = Path("figures/dashboard.png")
MEASURES = [  # title, baseline (None: new), target, how the target is said, axis top
    ("Reports with every approval (%)", 88, 100, "100", 110),
    ("Median days to payment", 17, 9, "9 or fewer", 20),
    ("Lines in the application (%)", None, 90, "90 by week 6", 110),
    ("Maintenance hours a week", None, 6, "6 or fewer", 10),
]


def draw_options(path: Path) -> None:
    sys.path.insert(0, str(ANALYSIS))
    from simulate import dollars, simulate  # Chapter 19's code and seed

    results = simulate()
    names = list(results)[::-1]  # the first option at the top
    fig, ax = plt.subplots(figsize=(6.5, 2.6), layout="constrained")
    for y, name in enumerate(names):
        low, median, high = np.percentile(results[name], [10, 50, 90], method="lower")
        ends = [low / 100_000, high / 100_000]  # butt caps end the bar at P10 and P90
        ax.plot(ends, [y, y], color="0.6", linewidth=6, solid_capstyle="butt")
        ax.plot(median / 100_000, y, "o", color="black")
        ax.text(34, y, f"median {dollars(median)}", va="center")  # a column, clear of 0
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_yticks(range(len(names)), names)
    ax.set_xlim(-100, 80)
    ax.set_xlabel("Three-year net value, P10 to P90 (thousands of dollars)")
    message = "Only keeping it, with the export, gains in most trials"
    fig.suptitle(message, x=0.02, ha="left")  # the title states what the chart shows
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(path, dpi=200, metadata={"Software": None})
    plt.close(fig)


def draw_dashboard(path: Path, weeks: dict[str, list[float]]) -> plt.Figure:
    """Weekly values for each measure, by title; none before the pilot starts."""
    fig, axes = plt.subplots(2, 2, figsize=(6.5, 4.4), layout="constrained")
    for ax, measure in zip(axes.flat, MEASURES, strict=True):  # four panels, four
        title, baseline, target, said, top = measure
        ax.axhline(target, color="black", linestyle="--", linewidth=1)
        ax.text(8.4, target, f"target {said}", ha="right", va="bottom")
        if baseline is not None:
            ax.plot(0, baseline, "s", color="0.5")
            ax.text(0.4, baseline, f"before: {baseline}", va="center")
        values = weeks.get(title, [])
        ax.plot(range(1, len(values) + 1), values, "o-", color="black")
        ax.set(xlim=(-0.5, 8.5), ylim=(0, top), xticks=range(9))
        ax.set_title(title, fontsize=10, loc="left")
        ax.spines[["top", "right"]].set_visible(False)
    fig.supxlabel("Week of the pilot (0: before it, from the audit and AP's records)")
    fig.savefig(path, dpi=200, metadata={"Software": None})
    return fig


def main() -> None:
    draw_options(OPTIONS)
    plt.close(draw_dashboard(DASHBOARD, weeks={}))  # results start August 9
    print(f"saved {OPTIONS} and {DASHBOARD}")


if __name__ == "__main__":
    main()
