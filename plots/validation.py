import matplotlib.pyplot as plt
import numpy as np
import config
from metrics.MetricsCoordinator import MetricsCoordinator
from metrics.utils import compute_confidence_interval


def prepare_data(filename: str, target_lam: float) -> dict[float, dict[str, tuple[float, float]]]:
    data = MetricsCoordinator.read_from_csv(filename, ["arrival_rate", "pc", "run", "mean_response_time_edge", "percentile_90_response_time_edge"])
    processed_data = {}

    for (lam, pc), metrics in data.items():
        if lam == target_lam:
            processed_data[pc] = {
                "edge": compute_confidence_interval(metrics["utilization_edge"])[:2],
                "cloud": compute_confidence_interval(metrics["utilization_cloud"])[:2],
            }

    return processed_data


def plot_utilizations(csv_input: str, figure_output: str, lam: float):
    dati = prepare_data(csv_input, lam)
    pcs = sorted(dati)

    # tempi medi di servizio (s) e punto in cui i due nodi hanno la stessa domanda di servizio
    m_e, m_c = 1 / config.CLASS_E_SERVICE_RATE, 1 / config.CLASS_C_SERVICE_RATE
    m_cloud, mu_cloud = 1 / config.CLOUD_SERVICE_RATE, config.CLOUD_SERVICE_RATE
    pc_star = m_e / (m_cloud - m_c)

    # curve teoriche (a regime); oltre la saturazione il Cloud restituisce al piu' mu_cloud job/s all'Edge
    x = np.linspace(0, 1, 400)
    flusso_cloud = np.minimum(lam * x, mu_cloud)
    teo_edge = lam * m_e + m_c * flusso_cloud
    teo_cloud = np.minimum(m_cloud * lam * x, 1.0)

    edge = [dati[pc]["edge"] for pc in pcs]
    cloud = [dati[pc]["cloud"] for pc in pcs]

    fig, ax = plt.subplots(figsize=(7, 4.8))

    ax.axvspan(0, pc_star, color="tab:blue", alpha=0.06, lw=0)
    ax.axvspan(pc_star, 1, color="tab:orange", alpha=0.06, lw=0)
    ax.axvline(pc_star, color="gray", ls="--", lw=1)

    ax.plot(x, teo_edge, color="tab:blue", lw=1, alpha=0.5)
    ax.plot(x, teo_cloud, color="tab:orange", lw=1, alpha=0.5)
    ax.errorbar(pcs, [m for m, _ in edge], yerr=[h for _, h in edge], fmt="o-", ms=2, lw=1.3,
                elinewidth=1, capsize=3, color="tab:blue", label="Nodo Edge")
    ax.errorbar(pcs, [m for m, _ in cloud], yerr=[h for _, h in cloud], fmt="s-", ms=2, lw=1.3,
                elinewidth=1, capsize=3, color="tab:orange", label="Nodo Cloud")

    ax.text(pc_star / 2, 1.07, "collo di bottiglia: Edge", ha="center", va="bottom", fontsize=9)
    ax.text((1 + pc_star) / 2, 1.07, "collo di bottiglia: Cloud", ha="center", va="bottom", fontsize=9)

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.05)
    ax.set_xticks(np.arange(0, 1.01, 0.1))
    ax.set_xlabel(r"Frazione di richieste eseguite sul Cloud ($p_c$)")
    ax.set_ylabel("Utilizzazione")
    ax.set_title(rf"Utilizzazione dei nodi al variare di $p_c$ ($\lambda$ = {lam:g} job/s)", pad=26)
    ax.grid(alpha=0.25)
    ax.legend(loc="lower right")
    ax.text(0, -0.17, "Punti: media delle repliche con intervallo di confidenza al 95%. "
                      "Linee: valori teorici a regime.", transform=ax.transAxes, fontsize=7, color="gray")

    fig.savefig(figure_output, dpi=200, bbox_inches="tight")