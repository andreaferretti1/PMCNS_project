import os

import matplotlib.pyplot as plt
import numpy as np
from metrics.acs import compute_autocorrelation


def plot_autocorrelation(
    batches: list[float],
    max_lag: int,
    figure_output: str,
    batch_size: int,
    metric_name: str
) -> None:
    
    output_dir = os.path.join("output", "autocorrelation")
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(output_dir, figure_output)

    k = len(batches)
    r = compute_autocorrelation(batches, max_lag=max_lag)[1:]
    lags = np.arange(1, len(r) + 1)
    band = 1.96 / np.sqrt(k)

    fig, ax = plt.subplots(figsize=(7, 4.2))

    # Disegno bande di confidenza
    ax.axhspan(-band, band, color="tab:blue", alpha=0.08, lw=0)
    ax.axhline(0, color="black", lw=0.8)
    ax.axhline(band, color="tab:red", ls="--", lw=1, label=rf"Banda 95% ($\pm 1.96/\sqrt{{k}} = \pm {band:.3f}$)")
    ax.axhline(-band, color="tab:red", ls="--", lw=1)

    # Disegno le linee verticali delle autocorrelazioni
    ax.stem(lags, r, linefmt="tab:blue", markerfmt="o", basefmt=" ")

    ax.set_xlim(0.5, len(r) + 0.5)
    ax.set_ylim(-1.05, 1.05)
    ax.set_xticks(lags)
    ax.set_xlabel("Lag $j$")
    ax.set_ylabel(r"Autocorrelazione $r[j]$")

    info = f"k={k}, b={batch_size}" if batch_size is not None else f"k={k}"
    ax.set_title(f"Autocorrelazione dei batch — {metric_name} ({info})")

    ax.grid(alpha=0.25)
    ax.legend(loc="upper right")

    fig.savefig(output_path, dpi=200, bbox_inches="tight")
    plt.close(fig)