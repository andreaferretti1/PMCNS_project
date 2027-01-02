from collections import defaultdict

from pathlib import Path

from metrics.BatchMetrics import BatchMetrics
from metrics.TransientMetrics import TransientMetrics
from metrics.Metrics import Metrics
import csv

class MetricsCoordinator:

    def __init__(self):

        self.mean_response_time_edge : list[float] = []
        self.utilization_edge : list[float] = []
        self.utilization_cloud : list[float] = []
        self.percentile_90_response_time_edge : list[float] = []


    def save_run(self, metrics : Metrics):

        if metrics.total_time > 0:
            self.mean_response_time_edge.append(metrics.mean_response_time_edge())
            self.percentile_90_response_time_edge.append(metrics.percentile_90_response_time_edge())
            self.utilization_edge.append(metrics.utilization_edge())
            self.utilization_cloud.append(metrics.utilization_cloud())

    @staticmethod
    def save_to_csv(results, filename: str) -> None:

        first = next(iter(results.values()))
        Path(filename).parent.mkdir(parents=True, exist_ok=True)
        with open(filename, mode='w', newline='') as file:
            writer = csv.writer(file)

            if isinstance(first, MetricsCoordinator):
                writer.writerow(["arrival_rate", 
                                 "pc", 
                                 "run", 
                                 "mean_response_time_edge", 
                                 "utilization_edge", 
                                 "utilization_cloud", 
                                 "percentile_90_response_time_edge"])

                for (arrival_rate, pc), metrics_coordinator in results.items():
                    for i, row in enumerate(zip(
                        metrics_coordinator.mean_response_time_edge,
                        metrics_coordinator.utilization_edge,
                        metrics_coordinator.utilization_cloud,
                        metrics_coordinator.percentile_90_response_time_edge,
                    ), 1):
                        writer.writerow([arrival_rate, pc, i, *row])

            elif isinstance(first, BatchMetrics):
                writer.writerow([
                    "arrival_rate", "pc", "batch",
                    "mean_response_time_edge", "response_time_cloud",
                    "utilization_edge", "utilization_cloud",
                    "percentile_90_response_time_edge", "population_queue_edge", "population_queue_cloud",
                ])
                for (arrival_rate, pc), bm in results.items():
                    for i, row in enumerate(zip(
                        bm.batch_rt_e,
                        bm.batch_rt_cloud,
                        bm.batch_utilization_edge,
                        bm.batch_utilization_cloud,
                        bm.batch_percentile_90,
                        bm.batch_population_queue_edge,
                        bm.batch_population_queue_cloud,
                    ), 1):
                        writer.writerow([arrival_rate, pc, i, *row])

            elif isinstance(first, list):
                writer.writerow(["arrival_rate", "pc", "batch", "population_edge"])
                for (arrival_rate, pc), pops in results.items():
                    for i, pop in enumerate(pops, 1):
                        writer.writerow([arrival_rate, pc, i, pop])

            elif isinstance(first, dict) and first and isinstance(next(iter(first.values())), TransientMetrics):
                writer.writerow([
                    "arrival_rate", "pc", "seed", "time",
                    "mean_response_time_edge", "response_time_cloud",
                    "utilization_edge", "utilization_cloud",
                    "percentile_90_response_time_edge", "population_queue_edge", "population_queue_cloud",
                ])
                for (arrival_rate, pc), runs in results.items():
                    for seed, tm in runs.items():
                        for (t, rt_e), (_, rt_c), (_, ue), (_, uc), (_, p90), (_, qe), (_, qc) in zip(
                            tm.transient_rt_e,
                            tm.transient_rt_cloud,
                            tm.transient_utilization_edge,
                            tm.transient_utilization_cloud,
                            tm.transient_percentile_90,
                            tm.transient_population_queue_edge,
                            tm.transient_population_queue_cloud
                        ):
                            writer.writerow([arrival_rate, pc, seed, t, rt_e, rt_c, ue, uc, p90, qe, qc])

            else:
                raise TypeError(f"Tipo non supportato per save_to_csv: {type(first)}")



    @staticmethod
    def read_from_csv(filename: str, cols_to_elim=()) -> dict[tuple[float, float], dict[str, list[float]]]:
        
        excluded = set(cols_to_elim)
        results = defaultdict(lambda: defaultdict(list))

        with open(filename, mode="r", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                key = (float(row["arrival_rate"]), float(row["pc"]))
                for col, value in row.items():
                    if col not in excluded:
                        results[key][col].append(float(value))

        return results


    @staticmethod
    def save_soglie_to_csv(results, filename: str) -> None:

        Path(filename).parent.mkdir(parents=True, exist_ok=True)
        with open(filename, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(["arrival_rate", "pc", "batch",
                             "population_edge",
                             "population_queue_edge", "population_queue_cloud",
                             "utilization_edge", "utilization_cloud"])

            for (arrival_rate, pc), bm in results.items():
                for i, row in enumerate(zip(
                    bm.batch_population_edge,
                    bm.batch_population_queue_edge,
                    bm.batch_population_queue_cloud,
                    bm.batch_utilization_edge,
                    bm.batch_utilization_cloud,
                ), 1):
                    writer.writerow([arrival_rate, pc, i, *row])