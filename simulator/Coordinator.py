from typing import Optional

from simulator.EventCalendar import EventCalendar, EventType, Event
from simulator.Job import Job, JobClass
from generators.Streams import Streams
from generators.rngs import selectStream
from generators.rvgs import Exponential, Bernoulli
from nodes.CloudNode import CloudNode
from nodes.EdgeNode import EdgeNode
from metrics.Metrics import Metrics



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



    def start_simulation(self, stop_max_clock: bool = True) -> Metrics:

        ## Campiono il primo arrivo
        self.schedule_scanner_arrival()

        ## Eseguo il loop della simulazione
        while not self.calendar.is_empty():

            ## Seleziono l'evento da simulare
            event_to_process: Event = self.calendar.get_next_event()

            if stop_max_clock and event_to_process.time > self.max_clock:

                self.clock = self.max_clock
                self.metrics.finalize(self.max_clock) 
                break

            assert event_to_process.time >= self.clock, (f"Clock decrescente")


            ## Aggiorno il clock
            self.clock = event_to_process.time

            match event_to_process.event_type:

                case EventType.EDGE_ARRIVAL:

                    ## Schedulo arrivo dagli scanner
                    self.schedule_scanner_arrival()

                    ## Aggiungo job in coda al nodo Edge
                    new_job: Job = Job(JobClass.E)
                    self.add_job_to_edge_queue(new_job)
                    self.metrics.event(EventType.EDGE_ARRIVAL, self.clock, new_job)


                case EventType.EDGE_ENDS:

                    ## Termino il servizio
                    completed_job = self.end_edge_node_service()

                    match completed_job.job_class:

                        case JobClass.E:

                            change_class = self.sample_class_change()
                            self.metrics.event(EventType.EDGE_ENDS, self.clock, completed_job, change_class)


                        case JobClass.C:

                            self.metrics.event(EventType.EDGE_ENDS, self.clock, completed_job)

                case EventType.CLOUD_ENDS:

                    ## Termino il servizio
                    self.end_cloud_node_service()

                    completed_job = Job(JobClass.C)
                    self.metrics.event(EventType.CLOUD_ENDS, self.clock, completed_job)

                    ## Implemento feedback nel nodo Edge
                    self.add_job_to_edge_queue(completed_job)
        
        return self.metrics


    def start_transient_analysis(self, stop_max_clock: bool = True) -> Metrics:

            ## Campiono il primo arrivo
            self.schedule_scanner_arrival()

            ## Eseguo il loop della simulazione
            while not self.calendar.is_empty():

                ## Seleziono l'evento da simulare
                event_to_process: Event = self.calendar.get_next_event()

                if stop_max_clock and event_to_process.time > self.max_clock:
                    break

                assert event_to_process.time >= self.clock, (f"Clock decrescente")

                ## Aggiorno il clock
                self.clock = event_to_process.time

                self.metrics.sample(self.clock)

                match event_to_process.event_type:

                    case EventType.EDGE_ARRIVAL:

                        ## Schedulo arrivo dagli scanner
                        self.schedule_scanner_arrival()

                        ## Aggiungo job in coda al nodo Edge
                        new_job: Job = Job(JobClass.E)
                        self.add_job_to_edge_queue(new_job)
                        self.metrics.event(EventType.EDGE_ARRIVAL, self.clock, new_job)

                    case EventType.EDGE_ENDS:

                        ## Termino il servizio
                        completed_job = self.end_edge_node_service()

                        match completed_job.job_class:

                            case JobClass.E:

                                change_class = self.sample_class_change()
                                self.metrics.event(EventType.EDGE_ENDS, self.clock, completed_job, change_class)

                            case JobClass.C:

                                self.metrics.event(EventType.EDGE_ENDS, self.clock, completed_job)

                    case EventType.CLOUD_ENDS:

                        ## Termino il servizio
                        self.end_cloud_node_service()

                        completed_job = Job(JobClass.C)
                        self.metrics.event(EventType.CLOUD_ENDS, self.clock, completed_job)

                        ## Implemento feedback nel nodo Edge
                        self.add_job_to_edge_queue(completed_job)

            if stop_max_clock:
                self.clock = self.max_clock
                self.metrics.sample(self.max_clock)
                self.metrics.finalize(self.max_clock)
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

    def sample_class_change(self) -> bool:

        selectStream(Streams.CLASS_CHANGE)
        change_class = Bernoulli(self.pc) == 1

        if change_class:
            self.add_job_to_cloud()

        return change_class


    def add_job_to_cloud(self) -> None:

        service_time = self.cloud_node.append_job()
        self.schedule_event(service_time, EventType.CLOUD_ENDS)


    def end_cloud_node_service(self) -> None:

        next_job_service_time = self.cloud_node.end_service()
        self.schedule_event(next_job_service_time, EventType.CLOUD_ENDS)



    def schedule_event(self, interval_time: Optional[float], event_type: EventType) -> None:

        if interval_time is not None:
            time_to_schedule = self.clock + interval_time
            self.calendar.schedule_event(time_to_schedule, event_type)