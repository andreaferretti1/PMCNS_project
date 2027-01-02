import os

import matplotlib.pyplot as plt
import numpy as np
from metrics.TransientMetrics import TransientMetrics


def plot_metric(
    data: dict[int, list[tuple[float, float]]],
    title: str,
    ylabel: str,
    filename: str,
) -> None:
    fig, ax = plt.subplots(figsize=(12, 6))
    colors = plt.cm.viridis(np.linspace(0.0, 1.0, len(data)))

    for (seed, points), color in zip(data.items(), colors):
        times, values = zip(*points)
        ax.plot(times, values, color=color, lw=1.2, label=f"Seed {seed}")

    ax.set_title(title)
    ax.set_xlabel("Tempo (s)")
    ax.set_ylabel(ylabel)
    ax.set_ylim(bottom=0.0)
    ax.grid(True, alpha=0.6)
    ax.legend(loc="lower right", fontsize=8.5)

    fig.savefig(filename, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_transient(runs: dict[int, TransientMetrics], arrival_rate: float, pc: float, output_dir: str) -> None:
    params = f"(λ={arrival_rate:g}, pc={pc:g})"
    suffix = f"lam_{arrival_rate:g}_pc_{pc:g}.png"
 
    os.makedirs(output_dir, exist_ok=True)

    rt_e = {seed: run.transient_rt_e for seed, run in runs.items()}
    rt_cloud = {seed: run.transient_rt_cloud for seed, run in runs.items()}
    util_edge = {seed: run.transient_utilization_edge for seed, run in runs.items()}
    util_cloud = {seed: run.transient_utilization_cloud for seed, run in runs.items()}
    p90 = {seed: run.transient_percentile_90 for seed, run in runs.items()}
    edge_queue = {seed: run.transient_population_queue_edge  for seed, run in runs.items()}
    cloud_queue = {seed: run.transient_population_queue_cloud for seed, run in runs.items()}

    plot_metric(rt_e, f"Analisi del Transitorio - Tempo di Risposta Medio nodo Edge Classe E {params}", "Tempo di risposta medio classe E (s)", os.path.join(output_dir, f"transient_rt_e_{suffix}"))
    plot_metric(rt_cloud, f"Analisi del Transitorio - Tempo di Risposta Medio nodo Cloud {params}", "Tempo di risposta medio Cloud (s)", os.path.join(output_dir, f"transient_rt_cloud_{suffix}"))
    plot_metric(util_edge, f"Analisi del Transitorio - Utilizzazione Edge {params}", "Utilizzazione Edge", os.path.join(output_dir, f"transient_utilization_edge_{suffix}"))  
    plot_metric(util_cloud, f"Analisi del Transitorio - Utilizzazione Cloud {params}", "Utilizzazione Cloud", os.path.join(output_dir, f"transient_utilization_cloud_{suffix}"))  
    plot_metric(p90, f"Analisi del Transitorio - 90° Percentile Edge Classe E {params}", "90° percentile classe E (s)", os.path.join(output_dir, f"transient_percentile_90_{suffix}"))
    plot_metric(edge_queue, f"Analisi del Transitorio - Popolazione coda nodo Edge {params}", "Job in coda", os.path.join(output_dir, f"transient_population_queue_edge_{suffix}"))
    plot_metric(cloud_queue, f"Analisi del Transitorio - Popolazione coda nodo Cloud {params}", "Job in coda", os.path.join(output_dir, f"transient_population_queue_cloud_{suffix}"))