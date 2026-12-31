import csv

from pathlib import Path

from metrics.MetricsCoordinator import MetricsCoordinator
from metrics.migliorativo.BatchMetricsMigliorativo import BatchMetricsMigliorativo
from metrics.migliorativo.TransientMetricsMigliorativo import TransientMetricsMigliorativo
from metrics.migliorativo.MetricsMigliorativo import MetricsMigliorativo

class MetricsCoordinatorMigliorativo(MetricsCoordinator):

    def __init__(self):
        super().__init__()
        self.server_active_edge : list[float] = []
        self.busy_server_edge : list [float] = []
        self.scaling_frequency  : list [float] = []

    def save_run(self, metrics : MetricsMigliorativo):
        super().save_run(metrics)

        if metrics.total_time > 0:
            self.server_active_edge.append(metrics.mean_server_edge())
            self.busy_server_edge.append(metrics.mean_busy_server())
            self.scaling_frequency.append(metrics.scaling_frequency())

    @staticmethod
    def save_to_csv(results, filename: str) -> None:

        first = next(iter(results.values()))
        Path(filename).parent.mkdir(parents=True, exist_ok=True)
        with open(filename, mode='w', newline='') as file:
            writer = csv.writer(file)


            if isinstance(first, BatchMetricsMigliorativo):
                writer.writerow([
                    "arrival_rate", "pc", "batch",
                    "mean_response_time_edge", "response_time_cloud",
                    "utilization_edge", "utilization_cloud",
                    "percentile_90_response_time_edge",
                    "servers_edge", "busy_servers_edge", "scaling_ops_min",
                ])
                for (arrival_rate, pc), bm in results.items():
                    for i, row in enumerate(zip(
                        bm.batch_rt_e,
                        bm.batch_rt_cloud,
                        bm.batch_utilization_edge,
                        bm.batch_utilization_cloud,
                        bm.batch_percentile_90,
                        bm.batch_server_edge,
                        bm.batch_busy_server,
                        bm.batch_scaling_ops,
                    ), 1):
                        writer.writerow([arrival_rate, pc, i, *row])

            elif isinstance(first, dict) and first and isinstance(next(iter(first.values())), TransientMetricsMigliorativo):
                writer.writerow([
                    "arrival_rate", "pc", "seed", "time",
                    "mean_response_time_edge", "response_time_cloud",
                    "utilization_edge", "utilization_cloud",
                    "percentile_90_response_time_edge",
                    "servers_edge", "busy_servers_edge", "scaling_ops_min",
                ])
                for (arrival_rate, pc), runs in results.items():
                    for seed, tm in runs.items():
                        for (t, rt_e), (_, rt_c), (_, ue), (_, uc), (_, p90), (_, x), (_, busy), (_, ops) in zip(
                            tm.transient_rt_e,
                            tm.transient_rt_cloud,
                            tm.transient_utilization_edge,
                            tm.transient_utilization_cloud,
                            tm.transient_percentile_90,
                            tm.transient_server_edge,
                            tm.transient_busy_server,
                            tm.transient_scaling_ops,
                        ):
                            writer.writerow([arrival_rate, pc, seed, t, rt_e, rt_c, ue, uc, p90, x, busy, ops])

            else:
                raise TypeError(f"Tipo non supportato per save_to_csv: {type(first)}")