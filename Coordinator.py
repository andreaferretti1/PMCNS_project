from typing import Optional

from EventCalendar import EventCalendar, EventType, Event
from Job import Job, JobClass
from generators.Streams import Streams
from generators.rngs import plantSeeds, selectStream
from generators.rvgs import Exponential, Bernoulli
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
        self.pc: float = pc

        self.edge_node: EdgeNode = EdgeNode((Streams.EDGE_SERVICE_E, Streams.EDGE_SERVICE_C), edge_service_rates)
        self.cloud_node: CloudNode = CloudNode(Streams.CLOUD_SERVICE, cloud_service_rate)

        plantSeeds(123456789)



    def start_simulation(self) -> None:

        ## Campiono il primo arrivo
        self.schedule_scanner_arrival()

        ## Eseguo il loop della simulazione
        while not self.calendar.is_empty():

            ## Seleziono l'evento da simulare
            event_to_process: Event = self.calendar.get_next_event()

            ## Aggiorno il clock
            self.clock = event_to_process.time

            match event_to_process.event_type:

                case EventType.EDGE_ARRIVAL:

                    ## Schedulo arrivo dagli scanner
                    self.schedule_scanner_arrival()

                    ## Aggiungo job in coda al nodo Edge
                    new_job: Job = Job(JobClass.E)
                    self.add_job_to_edge_queue(new_job)


                case EventType.EDGE_ENDS:

                    ## Termino il servizio
                    completed_job, next_job_service_time = self.edge_node.end_service()

                    ## Schedulo la terminazione del prossimo job nel nodo Edge
                    if next_job_service_time is not None:
                        time_to_schedule = self.clock + next_job_service_time
                        self.calendar.schedule_event(time_to_schedule, EventType.EDGE_ENDS)

                    match completed_job.job_class:

                        case JobClass.E:

                            selectStream(Streams.CLASS_CHANGE)
                            change_class = Bernoulli(self.pc) == 1
                            if change_class:
                                job_to_append: Job = Job(JobClass.C)
                                service_time = self.cloud_node.append_job(job_to_append)

                                if service_time is not None:
                                    self.calendar.schedule_event(service_time, EventType.CLOUD_ENDS)


                        case JobClass.C:
                            continue



                case EventType.CLOUD_ENDS:

                    ## Termino il servizio
                    completed_job, next_job_service_time = self.cloud_node.end_service()

                    ## Schedulo terminazione servizio del prossimo job sul nodo Edge
                    if next_job_service_time is not None:
                        time_to_schedule = self.clock + next_job_service_time
                        self.calendar.schedule_event(time_to_schedule, EventType.CLOUD_ENDS)

                    ## Implemento feedback nel nodo Edge
                    self.add_job_to_edge_queue(completed_job)


    def schedule_scanner_arrival(self) -> None:

        selectStream(Streams.ARRIVAL)
        interval_time_of_arrival = Exponential(1.0 / self.arrival_rate)
        time_to_schedule = self.clock + interval_time_of_arrival
        self.calendar.schedule_event(time_to_schedule, EventType.EDGE_ARRIVAL)


    def add_job_to_edge_queue(self, job: Job) -> None:

        service_time = self.edge_node.append_job(job)

        self.schedule_event(service_time, EventType.EDGE_ENDS)


    def schedule_event(self, interval_time: Optional[float], event_type: EventType) -> None:

        if interval_time is not None:
            time_to_schedule = self.clock + interval_time
            self.calendar.schedule_event(time_to_schedule, event_type)