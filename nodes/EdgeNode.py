from typing import Optional
from Job import Job
from Node import Node
from generators.Streams import Streams
from generators.rngs import selectStream
from generators.rvgs import Exponential
from Node import Node

class EdgeNode(Node):

    def __init__(self,
                 streams: tuple[Streams, Streams],
                 service_rates: tuple[float, float]):

        super().__init__()
        self.streams: tuple[Streams, Streams] = streams
        self.service_rates: tuple[float, float] = service_rates


    def sample_service_time(self) -> float:

        assert self.job_to_serve is not None

        ## Seleziono lo stream
        job_class = self.job_to_serve.job_class
        selectStream(self.streams[job_class])

        ## Campiono
        return Exponential(1.0 / self.service_rates[job_class])

