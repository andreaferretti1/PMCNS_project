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
    output_dir: str,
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



def plot_batch_means_overlay(
    data: dict[tuple[float, float], dict[str, list[float]]],
    metric_name: str,
    figure_output: str,
    output_dir: str,
    scenario: str,
    batch_size: float | None = None,
    ) -> None:
    """Sovrappone le medie cumulative di tutte le configurazioni di uno scenario.

    data : {(arrival_rate, pc): {nome_metrica: medie dei batch}}
    """
    os.makedirs(output_dir, exist_ok=True)

    configs = sorted(data)
    rates = sorted({lam for lam, _ in configs})
    pcs = sorted({pc for _, pc in configs})

    # S4: variano entrambi i parametri -> colore = pc, tratto = lambda
    both_vary = len(rates) > 1 and len(pcs) > 1
    n_colors = len(pcs) if both_vary else len(configs)
    if n_colors <= 10:
        colors = plt.get_cmap("tab10").colors[:n_colors]
    else:
        colors = plt.get_cmap("turbo")(np.linspace(0.05, 0.95, n_colors))
    styles = ["-", "--", ":", "-."]

    fig, ax = plt.subplots(figsize=(8, 4.8))
    lows, highs = [], []

    for i, (lam, pc) in enumerate(configs):
        j, mean, _ = cumulative_confidence_interval(data[(lam, pc)][metric_name])

        color = colors[pcs.index(pc)] if both_vary else colors[i]
        style = styles[rates.index(lam) % len(styles)] if both_vary else "-"

        parts = []
        if len(rates) > 1:
            parts.append(f"λ={lam:g}")
        if len(pcs) > 1:
            parts.append(f"pc={pc:g}")
        label = ", ".join(parts) or f"λ={lam:g}, pc={pc:g}"

        ax.plot(j, mean, color=color, ls=style, lw=1.4, label=label)

        # I primi batch sono molto instabili: non contano per la scala
        skip = min(5, len(mean) // 4)
        lows.append(mean[skip:].min())
        highs.append(mean[skip:].max())

    low, high = min(lows), max(highs)
    pad = 0.08 * (high - low) if high > low else 0.1 * abs(high) + 1e-9
    ax.set_ylim(low - pad, high + pad)

    info = [scenario]
    if len(rates) == 1:
        info.append(f"λ={rates[0]:g}")
    if len(pcs) == 1:
        info.append(f"pc={pcs[0]:g}")
    info.append(f"k={len(data[configs[0]][metric_name])}")
    if batch_size is not None:
        info.append(f"b={batch_size:g}")

    ax.set_title(f"Media cumulativa dei batch — {metric_name}\n({', '.join(info)})", fontsize=11)
    ax.set_xlabel("Numero di batch")
    ax.set_ylabel(metric_name)
    ax.grid(alpha=0.25)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14),
              ncol=min(4, len(configs)), fontsize=8.5, frameon=False)

    fig.savefig(os.path.join(output_dir, figure_output), dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_population(
    data: dict[tuple[float, float], dict[str, list[float]]],
    metric_name: str,
    figure_output: str,
    output_dir: str,
    ylabel: str | None = None,
    confidence_level: float = 0.95,
) -> None:
    """Media finale (con IC) in funzione di lambda, con una curva per ciascun pc."""
    os.makedirs(output_dir, exist_ok=True)

    rates = sorted({lam for lam, _ in data})
    pcs = sorted({pc for _, pc in data})
    colors = plt.get_cmap("tab10").colors

    fig, ax = plt.subplots(figsize=(8.5, 5))

    for i, pc in enumerate(pcs):
        xs, means, hws = [], [], []
        for lam in rates:
            if (lam, pc) in data and metric_name in data[(lam, pc)]:
                mean, hw, _, _ = compute_confidence_interval(
                    data[(lam, pc)][metric_name], confidence_level
                )
                xs.append(lam)
                means.append(mean)
                hws.append(hw)

        ax.errorbar(
            xs, means, yerr=hws,
            marker="o", markersize=4, lw=1.5, capsize=3,
            color=colors[i % len(colors)],
            label=f"pc = {pc:g}",
        )

    ax.set_title(f"{ylabel or metric_name} al variare di λ e pc (IC {confidence_level * 100:g}%)")
    ax.set_xlabel("Tasso di arrivo λ (scan/s)")
    ax.set_ylabel(ylabel or metric_name)
    ax.grid(alpha=0.25)
    ax.legend(title="Probabilità Cloud", loc="upper left", ncol=2, fontsize=8.5)

    fig.savefig(os.path.join(output_dir, figure_output), dpi=200, bbox_inches="tight")
    plt.close(fig)