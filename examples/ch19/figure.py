"""Draw the simulated three-year net value of three options (fictional case).

One histogram outline per option, from simulate.py's trials, saved as the PNG the
chapter shows. Line styles differ as well as colors, so the figure reads in print.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from simulate import simulate

FIGURE = Path("figures/net-value.png")
STYLES = {
    "Keep building, with the export": "-",
    "v1.7 as it is, no export": "--",
    "Buy Product P": ":",
}


def draw(path: Path = FIGURE) -> None:
    results = simulate()
    fig, ax = plt.subplots(figsize=(6.5, 3.4), layout="constrained")
    bins = np.arange(-120, 80.1, 2.5)  # thousands of dollars: $2,500 a bin
    for name, style in STYLES.items():
        thousands = results[name] / 100_000  # cents to thousands, for the axis only
        ax.hist(
            thousands,
            bins=bins,
            histtype="step",
            linestyle=style,
            linewidth=1.5,
            label=name,
        )
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_ylim(0, 1700)  # room above the outlines for the legend
    ax.set_xlabel("Three-year net value (thousands of dollars)")
    ax.set_ylabel("Trials (of 20,000)")
    ax.legend(frameon=False, loc="upper right")
    path.parent.mkdir(exist_ok=True)
    fig.savefig(path, dpi=200, metadata={"Software": None})
    plt.close(fig)


if __name__ == "__main__":
    draw()
    print(f"saved {FIGURE}")
