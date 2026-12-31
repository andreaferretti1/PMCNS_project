from metrics.TransientMetrics import TransientMetrics
from metrics.migliorativo.MetricsMigliorativo import MetricsMigliorativo


class TransientMetricsMigliorativo(MetricsMigliorativo, TransientMetrics):

    def __init__(self, *args, **args_name):
        self.transient_server_edge = [(0.0, 1.0)]
        self.transient_busy_server = [(0.0, 0.0)]
        self.transient_scaling_ops = [(0.0, 0.0)]
        super().__init__(*args, **args_name)

    def record_sample(self) -> None:
        super().record_sample()
        t = self.sample_time
        self.transient_server_edge.append((t, self.mean_server_edge()))
        self.transient_busy_server.append((t, self.mean_busy_server()))
        self.transient_scaling_ops.append((t, self.scaling_frequency()))        