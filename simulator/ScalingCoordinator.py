from generators.Streams import Streams
from nodes.ScalableEdgeNode import ScalableEdgeNode
from nodes.ScalingController import ScalingController
from simulator.Coordinator import Coordinator


class ScalingCoordinator(Coordinator):

    def __init__(self,
                 max_clock: float,
                 arrival_rate: float,
                 edge_service_rates: tuple[float, float],
                 cloud_service_rate: float,
                 pc: float):

        super().__init__(max_clock,
                         arrival_rate,
                         edge_service_rates,
                         cloud_service_rate,
                         pc)

        self.edge_node = ScalableEdgeNode((Streams.EDGE_SERVICE_E, Streams.EDGE_SERVICE_C), edge_service_rates)
        self.scaling_controller = ScalingController()

