from typing import Optional

from generators.Streams import Streams
from nodes.ScalableEdgeNode import ScalableEdgeNode
from nodes.ScalingController import ScalingController
from simulator.Coordinator import Coordinator
from simulator.EventCalendar import EventType
from simulator.Job import Job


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




    def schedule_event(self, interval_time: Optional[float], event_type: EventType, job: Optional[Job] = None) -> None:

        ## Se l'intervallo di tempo non è None programmo l'evento
        if interval_time is not None:
            time_to_schedule = self.clock + interval_time
            self.calendar.schedule_event(time_to_schedule, event_type, job)



    def add_job_to_edge_queue(self, job: Job) -> None:
        ## Aggiungo il job alla coda del nodo Edge
        service_time = self.edge_node.append_job(job)

        ## Programmo l'evento nell'EventCalendar
        self.schedule_event(service_time, EventType.EDGE_ENDS, job)


    def end_edge_node_service(self) -> Job:




