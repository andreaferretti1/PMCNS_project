from collections import deque
from typing import Optional, Deque
from generators.Streams import Streams
from generators.rngs import selectStream
from generators.rvgs import Exponential
from simulator.Job import Job


class EdgeNode:

    def __init__(self,
                 streams: tuple[Streams, Streams],
                 service_rates: tuple[float, float]):

        super().__init__()
        self.queue: Deque[Job] = deque()
        self.streams: tuple[Streams, Streams] = streams
        self.service_rates: tuple[float, float] = service_rates



    def end_service(self) -> tuple[Job, Optional[float]]:

        completed_job = self.queue.popleft()
        next_job_service_time = None

        if len(self.queue) > 0:
            next_job_service_time = self.sample_service_time()

        return completed_job, next_job_service_time




    def append_job(self, job: Job) -> Optional[float]:

        self.queue.append(job)

        if len(self.queue) == 1:
            return self.sample_service_time()

        return None




    def sample_service_time(self) -> float:

        assert len(self.queue) > 0

        ## Seleziono lo stream
        job_class = self.queue[0].job_class
        selectStream(self.streams[job_class])

        ## Campiono
        return Exponential(1.0 / self.service_rates[job_class])

