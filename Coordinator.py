from EventCalendar import EventCalendar, EventType, Event
from generators.Streams import Streams
from generators.rngs import plantSeeds, selectStream
from generators.rvgs import Exponential
from nodes.CloudNode import CloudNode
from nodes.EdgeNode import EdgeNode



class Coordinator:

    def __init__(self, max_clock: float,
                 arrival_rate: float,
                 edge_service_rates: tuple[float, float],
                 cloud_service_rate: float,
                 pc: float):

        self.clock: float= 0.0
        self.max_clock: float = max_clock

        self.calendar: EventCalendar = EventCalendar()

        self.arrival_rate: float = arrival_rate
        self.edge_service_rates: tuple[float, float]= edge_service_rates
        self.cloud_service_rate: float = cloud_service_rate
        self.pc: float = pc

        self.edge_node: EdgeNode = EdgeNode((Streams.EDGE_SERVICE_E, Streams.EDGE_SERVICE_C), edge_service_rates)
        self.cloud_node: CloudNode = CloudNode(Streams.CLOUD_SERVICE, cloud_service_rate)
        plantSeeds(123456789)



    def start_simulation(self) -> None:

        ## Campiono il primo arrivo
        selectStream(Streams.ARRIVAL)
        interval_time_of_arrival: float = Exponential(1.0 / ARRIVAL_RATE)

        self.calendar.schedule_event(interval_time_of_arrival, EventType.EDGE_ARRIVAL)

        ## Eseguo il loop della simulazione
        while not self.calendar.is_empty():

            ## Seleziono l'evento da simulare
            event_to_process: Event = self.calendar.get_next_event()

            ## Aggiorno il clock
            self.clock = event_to_process.time

            match event_to_process.event_type:
                case EventType.EDGE_ARRIVAL:
                    selectStream(Streams.ARRIVAL)
                    interval_time_of_arrival = Exponential(1.0 / ARRIVAL_RATE)
                    time_to_schedule = self.clock + interval_time_of_arrival
                    self.calendar.schedule_event(time_to_schedule, EventType.EDGE_ARRIVAL)

                case EventType.EDGE_ENDS:



                case EventType.CLOUD_ARRIVAL:



                case EventType.CLOUD_ENDS:













