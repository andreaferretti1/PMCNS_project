import config
from metrics.Metrics import Metrics


class TransientMetrics(Metrics):

    def __init__(self, sample_interval: float = config.SAMPLE) -> None:
        super().__init__()
        self.sample_interval: float = sample_interval
        self.sample_time: float = sample_interval

        self.transient_rt_e: list[tuple[float, float]] = [(0.0, 0.0)]
        self.transient_rt_cloud: list[tuple[float, float]] = [(0.0, 0.0)]
        self.transient_utilization_edge: list[tuple[float, float]] = [(0.0, 0.0)]
        self.transient_utilization_cloud: list[tuple[float, float]] = [(0.0, 0.0)]
        self.transient_percentile_90: list[tuple[float, float]] = [(0.0, 0.0)]

        self.transient_population_queue_edge: list[tuple[float, float]] = [(0.0, 0.0)]
        self.transient_population_queue_cloud: list[tuple[float, float]] = [(0.0, 0.0)]


    def sample(self, clock: float) -> None:
        while clock >=  self.sample_time:
            self.advance_time(self.sample_time)

            self.record_sample()

            self.sample_time += self.sample_interval

    def record_sample(self)-> None:
        self.transient_rt_e.append((self.sample_time, self.mean_response_time_edge()))
        self.transient_rt_cloud.append((self.sample_time, self.response_time_cloud()))
        self.transient_utilization_edge.append((self.sample_time, self.utilization_edge()))
        self.transient_utilization_cloud.append((self.sample_time, self.utilization_cloud()))
        self.transient_percentile_90.append((self.sample_time, self.percentile_90_response_time_edge()))

        self.transient_population_queue_edge.append((self.sample_time, self.population_queue_edge()))
        self.transient_population_queue_cloud.append((self.sample_time, self.population_queue_cloud()))
