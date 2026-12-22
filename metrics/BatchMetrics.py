import config
from metrics.Metrics import Metrics


class BatchMetrics(Metrics):

    def __init__(self, num_batches: int, batch_size: float) -> None:
        super().__init__()
        self.num_batches: int = num_batches
        self.batch_size: float = batch_size

        self.cut: float = config.WARMUP

        self.batch_rt_e: list[float] = []
        self.batch_rt_cloud: list[float] = []
        self.batch_utilization_edge: list[float] = []
        self.batch_utilization_cloud: list[float] = []
        self.batch_percentile_90: list[float] = []
        self.jobs_processed: int = 0

    def update(self, clock: float) -> bool:

        events_to_process = self.num_batches * self.batch_size


        if len(self.batch_rt_e) < self.num_batches and clock >= self.cut and self.jobs_processed <= events_to_process:
            self.advance_time(self.cut)


            self.batch_rt_e.append(self.mean_response_time_edge())
            self.batch_rt_cloud.append(self.response_time_cloud())
            self.batch_utilization_edge.append(self.utilization_edge())
            self.batch_utilization_cloud.append(self.utilization_cloud())
            self.batch_percentile_90.append(self.percentile_90_response_time_edge())

            self.reset()
            self.cut += self.batch_size
            self.jobs_processed += 1

        if self.jobs_processed == events_to_process: return False     # continue_simulation in Coordinator posto a False

        return True # continue_simulation in Coordinator posto a True


    def event(self, event_type, clock, job, change_class = False):

        if clock >= self.cut:
            super().event(event_type, clock, job, change_class = False)