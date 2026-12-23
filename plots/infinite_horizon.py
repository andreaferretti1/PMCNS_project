import matplotlib.pyplot as plt
import numpy as np
from metrics.utils import compute_confidence_interval


def media_cumulativa_ic(batch_means, confidence_level=0.95):
    x = np.asarray(batch_means, dtype=float)
    j = np.arange(2, len(x) + 1)
    media, semi = [], []
    for k in j:
        m, hw, _, _ = compute_confidence_interval(x[:k], confidence_level)
        media.append(m)
        semi.append(hw)
    return j, np.array(media), np.array(semi)




def grafico_batch_means(df, metriche, filtro=None, livello=0.95, titolo_comune="",
                        valore_teorico=None, salva=None):
    """
    df        : DataFrame con una riga per batch, in ordine cronologico
    metriche  : lista di tuple (colonna, titolo, etichetta_y)
    filtro    : dict {colonna: valore} per selezionare una configurazione
                (es. {"lambda": 1.4, "pc": 0.4})
    valore_teorico : dict {colonna: valore} opzionale, linea orizzontale di riferimento
    salva     : percorso del file di output (se None, plt.show())
    """
    if filtro:
        for col, val in filtro.items():
            df = df[df[col] == val]
    fig, assi = plt.subplots(len(metriche), 1, figsize=(9, 4.5 * len(metriche)), squeeze=False)
    for ax, (col, titolo, ylabel) in zip(assi[:, 0], metriche):
        j, m, s = media_cumulativa_ic(df[col].dropna().to_numpy(), livello)
        ax.plot(j, m, color="blue", label="Media cumulativa dei batch")
        ax.fill_between(j, m - s, m + s, color="blue", alpha=0.2,
                        label=f"IC al {livello*100:.0f}%")
        if valore_teorico and col in valore_teorico:
            ax.axhline(valore_teorico[col], color="red", ls="--", label="Valore teorico")
        ax.set_title(f"{titolo_comune} {titolo}".strip())
        ax.set_xlabel("Numero di batch")
        ax.set_ylabel(ylabel)
        ax.grid(True)
        ax.legend(loc="lower right")
        if len(m) > 5:                       # scala y: ignora il primo tratto con IC enorme
            lo, hi = np.nanmin(m[1:] - s[1:]), np.nanmax(m[5:] + s[5:])
            pad = 0.5 * (hi - lo)
            ax.set_ylim(lo - pad, hi + pad)
    fig.tight_layout()
    if salva:
        fig.savefig(salva, dpi=150)
        plt.close(fig)
    else:
        plt.show()