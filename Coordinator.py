from typing import Optional

from EventCalendar import EventCalendar, EventType, Event
from Job import Job, JobClass
from generators.Streams import Streams
from generators.rngs import plantSeeds, selectStream
from generators.rvgs import Exponential, Bernoulli
from nodes.CloudNode import CloudNode
from nodes.EdgeNode import EdgeNode
from metrics.Metrics import Metrics
from nodes.states import ServerState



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

        self.metrics: Metrics = Metrics()

        plantSeeds(123456789)



    def start_simulation(self) -> Metrics:

        ## Campiono il primo arrivo
        self.schedule_scanner_arrival()

        ## Eseguo il loop della simulazione
        while not self.calendar.is_empty():

            ## Seleziono l'evento da simulare
            event_to_process: Event = self.calendar.get_next_event()

            # Aggiunto per cacolare l'utilizzazione dei nodi Edge e Cloud
            delta_t = event_to_process.time - self.clock
            self.metrics.add_busy_time(delta_t, self.edge_node.server_state == ServerState.BUSY, self.cloud_node.server_state == ServerState.BUSY)

            ## Aggiorno il clock
            self.clock = event_to_process.time

            match event_to_process.event_type:

                case EventType.EDGE_ARRIVAL:

                    ## Schedulo arrivo dagli scanner
                    self.schedule_scanner_arrival()

                    ## Aggiungo job in coda al nodo Edge
                    new_job: Job = Job(JobClass.E, arrival_time = self.clock)
                    self.add_job_to_edge_queue(new_job)


                case EventType.EDGE_ENDS:

                    ## Termino il servizio
                    completed_job = self.end_edge_node_service()

                    match completed_job.job_class:
                        case JobClass.E:

                            self.sample_class_change(completed_job)

                        case JobClass.C:
                            continue

                case EventType.CLOUD_ENDS:

                    ## Termino il servizio
                    completed_job = self.end_cloud_node_service()

                    ## Implemento feedback nel nodo Edge
                    self.add_job_to_edge_queue(completed_job)
        
        return self.metrics




    def schedule_scanner_arrival(self) -> None:

        selectStream(Streams.ARRIVAL)
        interval_time_of_arrival = Exponential(1.0 / self.arrival_rate)
        time_to_schedule = self.clock + interval_time_of_arrival
        # Aggiunto per evitare un loop infinito
        if time_to_schedule <= self.max_clock:
            self.calendar.schedule_event(time_to_schedule, EventType.EDGE_ARRIVAL)


    def add_job_to_edge_queue(self, job: Job) -> None:

        service_time = self.edge_node.append_job(job)
        self.schedule_event(service_time, EventType.EDGE_ENDS)


    def end_edge_node_service(self) -> Job:

        completed_job, next_job_service_time = self.edge_node.end_service()
        self.schedule_event(next_job_service_time, EventType.EDGE_ENDS)
        return completed_job

    def sample_class_change(self, completed_job: Job) -> None:

        selectStream(Streams.CLASS_CHANGE)
        change_class = Bernoulli(self.pc) == 1

        if change_class:
            self.add_job_to_cloud_queue()
        else:
            # Aggiunto per calcolare il tempo di risposta del job di classe E e registrarlo per le metriche
            self.metrics.add_response_time_edge(self.clock - completed_job.arrival_time)


    def add_job_to_cloud_queue(self) -> None:

        job_to_append: Job = Job(JobClass.C)
        service_time = self.cloud_node.append_job(job_to_append)
        self.schedule_event(service_time, EventType.CLOUD_ENDS)


    def end_cloud_node_service(self) -> Job:

        completed_job, next_job_service_time = self.cloud_node.end_service()
        self.schedule_event(next_job_service_time, EventType.CLOUD_ENDS)
        return completed_job



    def schedule_event(self, interval_time: Optional[float], event_type: EventType) -> None:

        if interval_time is not None:
            time_to_schedule = self.clock + interval_time
            self.calendar.schedule_event(time_to_schedule, event_type)