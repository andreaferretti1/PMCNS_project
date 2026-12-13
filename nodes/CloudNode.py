from typing import Optional

from generators.Streams import Streams
from generators.rngs import selectStream
from generators.rvgs import Exponential


class CloudNode:

    def __init__(self,
                 stream: Streams,
                 service_rate: float):

        super().__init__()
        self.jobs_to_serve = 0
        self.stream: Streams = stream
        self.service_rate: float = service_rate

    def append_job(self) -> Optional[float]:

        self.jobs_to_serve += 1

        if self.jobs_to_serve == 1:
            return self.sample_service_time()

        return None


    def end_service(self) -> Optional[float]:

        next_job_service_time = None
        self.jobs_to_serve -= 1

        if self.jobs_to_serve > 0:
            next_job_service_time = self.sample_service_time()

        return next_job_service_time



    def sample_service_time(self) -> float:

        assert self.jobs_to_serve > 0

        ## Seleziono lo stream
        selectStream(self.stream)

        ## Campiono
        return Exponential(1.0 / self.service_rate)
