from EventCalendar import EventCalendar, EventType
from generators.Streams import Streams
from generators.rngs import plantSeeds, selectStream
from generators.rvgs import Exponential
from nodes.Node import Node


EDGE_SERVICE_RATE, CLOUD_SERVICE_RATE = ##TODO(Guarda valori sul libro)

ARRIVAL_RATE = ##TODO(decidi come generare i vari lambda)

class Coordinator:

    def __init__(self, max_clock: float):
        self.clock: float= 0.0
        self.calendar: EventCalendar = EventCalendar()
        self.edge_node: Node = Node(EDGE_SERVICE_RATE, Streams.EDGE_SERVICE, 0)
        self.cloud_node: Node = Node(CLOUD_SERVICE_RATE, Streams.CLOUD_SERVICE, 1)
        self.max_clock: float = max_clock
        plantSeeds(123456789)

    def start_simulation(self) -> None:

        selectStream(Streams.ARRIVAL)
        time_of_arrival: float = Exponential(1.0 / ARRIVAL_RATE)

        self.calendar.schedule_event(time_of_arrival, EventType.ARRIVAL)

        while not self.calendar.is_empty():










