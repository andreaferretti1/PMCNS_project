from generators.Streams import Streams
from nodes.Node import Node
from generators.rngs import selectStream
from generators.rvgs import Exponential


class CloudNode(Node):


    def __init__(self,
                 stream: Streams,
                 service_rate: float):

        super().__init__()
        self.stream: Streams = stream
        self.service_rate: float = service_rate


    def sample_service_time(self) -> float:

        ## Seleziono lo stream
        selectStream(self.stream)

        ## Campiono
        return Exponential(1.0 / self.service_rate)
