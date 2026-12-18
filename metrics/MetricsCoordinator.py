from collections import defaultdict

from metrics.Metrics import Metrics
import csv

class MetricsCoordinator:

    def __init__(self):

        self.mean_response_time_edge : list[float] = []
        self.utilization_edge : list[float] = []
        self.utilization_cloud : list[float] = []
        self.percentile_90_response_time_edge : list[float] = []


    def save_run(self, metrics : Metrics):

        if metrics.counter_class_e > 0:
            self.mean_response_time_edge.append(metrics.mean_response_time_edge())
            self.percentile_90_response_time_edge.append(metrics.percentile_90_response_time_edge())

        if metrics.total_time > 0:
            self.utilization_edge.append(metrics.utilization_edge())
            self.utilization_cloud.append(metrics.utilization_cloud())

    @staticmethod
    def save_to_csv(results, filename: str = "results.csv") -> None:

        with open(filename, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(["arrival_rate", 
                             "pc", 
                             "run", 
                             "mean_response_time_edge", 
                             "utilization_edge", 
                             "utilization_cloud", 
                             "percentile_90_response_time_edge"])

            for (arrival_rate, pc), metrics_coordinator in results.items():
                for i in range(len(metrics_coordinator.mean_response_time_edge)):
                    writer.writerow([
                        arrival_rate,
                        pc,
                        i + 1,
                        metrics_coordinator.mean_response_time_edge[i],
                        metrics_coordinator.utilization_edge[i],
                        metrics_coordinator.utilization_cloud[i],
                        metrics_coordinator.percentile_90_response_time_edge[i]
                    ])



    @staticmethod
    def read_from_csv(filename: str = "results.csv") -> dict[tuple[float, float], dict[str, list[float]]]:

        cols_to_elim = {"arrival_rate", "pc", "run"}
        results = defaultdict(lambda: defaultdict(list))

        with open(filename, mode="r", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                key = (float(row["arrival_rate"]), float(row["pc"]))
                for col, value in row.items():
                    if col not in cols_to_elim:
                        results[key][col].append(float(value))

        return results