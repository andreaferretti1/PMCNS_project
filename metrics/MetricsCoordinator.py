from metrics.Metrics import Metrics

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