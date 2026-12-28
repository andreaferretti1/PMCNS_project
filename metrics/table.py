from metrics.MetricsCoordinator import MetricsCoordinator
from metrics.utils import compute_confidence_interval


def print_infinite_tables(csv_path: str) -> None:
    """Stampa, per ogni metrica, media ± IC 95% con lambda sulle righe e pc sulle colonne."""
    data = MetricsCoordinator.read_from_csv(csv_path, ["arrival_rate", "pc", "batch"])
    rates = sorted({lam for lam, _ in data})
    pcs = sorted({pc for _, pc in data})

    for name in next(iter(data.values())):
        print(f"\n{name} (media ± IC 95%)")
        print(f"{'lambda / pc':<12}" + "".join(f"{pc:>16g}" for pc in pcs))

        for lam in rates:
            row = f"{lam:<12g}"
            for pc in pcs:
                if (lam, pc) in data:
                    mean, hw, _, _ = compute_confidence_interval(data[(lam, pc)][name])
                    cell = f"{mean:.3f} ± {hw:.3f}"
                else:
                    cell = "-"
                row += f"{cell:>16}"
            print(row)