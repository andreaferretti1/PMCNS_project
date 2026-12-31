from metrics.BatchMetrics import BatchMetrics
from metrics.migliorativo.MetricsMigliorativo import MetricsMigliorativo

class BatchMetricsMigliorativo(MetricsMigliorativo, BatchMetrics):
    
    def __init__(self, num_batches, batch_size):
        self.batch_server_edge = []
        self.batch_busy_server = []
        self.batch_scaling_ops = []
        super().__init__(num_batches, batch_size)

    def record_batch(self):
        super().record_batch()
        self.batch_server_edge.append(self.mean_server_edge())
        self.batch_busy_server.append(self.mean_busy_server())
        self.batch_scaling_ops.append(self.scaling_frequency())
