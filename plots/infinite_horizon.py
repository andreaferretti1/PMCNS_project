import os

import matplotlib.pyplot as plt
import numpy as np
from metrics.utils import compute_confidence_interval


def cumulative_confidence_interval(
    batches: list[float],
    confidence_level: float = 0.95,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Dopo j batch (j = 2..k): media cumulativa e semi-ampiezza dell'IC."""
    x = np.asarray(batches, dtype=float)
    if len(x) < 2:
        raise ValueError(f"Servono almeno 2 batch, ricevuti {len(x)}.")

    j = np.arange(2, len(x) + 1)
    means, half_widths = [], []
    for n in j:
        mean, half_width, _, _ = compute_confidence_interval(x[:n], confidence_level)
        means.append(mean)
        half_widths.append(half_width)
    return j, np.array(means), np.array(half_widths)


def plot_batch_means(
    batches: list[float],
    figure_output: str,
    metric_name: str,
    ylabel: str | None = None,
    batch_size: float | None = None,
    confidence_level: float = 0.95,
    theoretical_value: float | None = None,
) -> None:
    """Grafico della media cumulativa delle medie dei batch con IC (t di Student).

    batches           : medie dei batch, in ordine cronologico (una metrica, una configurazione)
    figure_output     : percorso del file di output
    metric_name       : nome della metrica, usato nel titolo
    ylabel            : etichetta dell'asse y (default: metric_name)
    batch_size        : opzionale, mostrato nel titolo
    theoretical_value : opzionale, linea orizzontale di riferimento
    """

    output_dir = os.path.join("output", "infinite")
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(output_dir, figure_output)

    j, mean, half_width = cumulative_confidence_interval(batches, confidence_level)
    k = len(batches)

    fig, ax = plt.subplots(figsize=(7, 4.2))

    ax.plot(j, mean, color="tab:blue", lw=1.4, label="Media cumulativa dei batch")
    ax.fill_between(
        j, mean - half_width, mean + half_width, color="tab:blue", alpha=0.2,
        label=rf"IC {confidence_level * 100:g}% (finale: ${mean[-1]:.4g} \pm {half_width[-1]:.2g}$)",
    )
    if theoretical_value is not None:
        ax.axhline(theoretical_value, color="tab:red", ls="--", lw=1, label="Valore teorico")

    # Scala dell'asse y: ignora i primi batch, dove l'IC è molto largo
    skip = min(5, len(mean) // 4)
    low = np.min((mean - half_width)[skip:])
    high = np.max((mean + half_width)[skip:])
    pad = 0.5 * (high - low) if high > low else 0.1 * abs(high) + 1e-9
    ax.set_ylim(low - pad, high + pad)

    info = f"k={k}, b={batch_size:g}" if batch_size is not None else f"k={k}"
    ax.set_title(f"Media cumulativa dei batch — {metric_name} ({info})")
    ax.set_xlabel("Numero di batch")
    ax.set_ylabel(ylabel or metric_name)
    ax.grid(alpha=0.25)
    ax.legend(loc="upper right", fontsize=8.5)

    fig.savefig(output_path, dpi=200, bbox_inches="tight")
    plt.close(fig)