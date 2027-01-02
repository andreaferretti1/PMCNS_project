from typing import Optional

from metrics.TransientMetrics import TransientMetrics
from metrics.BatchMetrics import BatchMetrics
from simulator.EventCalendar import EventCalendar, EventType, Event
from simulator.Job import Job, JobClass
from generators.Streams import Streams
from generators.rngs import selectStream
from generators.rvgs import Exponential, Bernoulli
from nodes.CloudNode import CloudNode
from nodes.EdgeNode import EdgeNode
from metrics.Metrics import Metrics



class Coordinator:

    metrics_class = Metrics
    transient_metrics_class = TransientMetrics
    batch_metrics_class = BatchMetrics

    def __init__(self,
                 max_clock: float,
                 arrival_rate: float,
                 edge_service_rates: tuple[float, float],
                 cloud_service_rate: float,
                 pc: float):

        self.clock: float= 0.0
        self.max_clock: float = max_clock

        self.calendar: EventCalendar = EventCalendar()

        self.arrival_rate: float = arrival_rate
        self.pc: float = pc

        self.edge_node = EdgeNode((Streams.EDGE_SERVICE_E, Streams.EDGE_SERVICE_C), edge_service_rates)
        self.cloud_node: CloudNode = CloudNode(Streams.CLOUD_SERVICE, cloud_service_rate)

        self.metrics: Metrics = self.metrics_class()



    def start_simulation(self, stop_max_clock: bool = True) -> Metrics:

        ## Campiono il primo arrivo
        self.schedule_scanner_arrival()

        ## Eseguo il loop della simulazione
        while not self.calendar.is_empty():

            ## Seleziono l'evento da simulare
            event_to_process: Event = self.calendar.get_next_event()

            ## Controllo se sono arrivato a MAX_CLOCK e se non devo processare gli eventi
            ## già presenti in EventCalendar ma che avvengono dopo MAX_CLOCK
            if stop_max_clock and event_to_process.time > self.max_clock:

                ## Aggiorno il clock attuale al valore di MAX_CLOCK per aggiornare correttamente le metriche,
                ## altrimenti non tengo conto del tempo intercorso tra clock e max_clock
                self.clock = self.max_clock
                self.metrics.finalize(self.max_clock)
                break

            assert event_to_process.time >= self.clock, f"Clock decrescente"


            ## Aggiorno il clock
            self.clock = event_to_process.time

            ## Eseguo lo step di processamento dell'evento
            self.simulation_step(event_to_process)
        
        return self.metrics


    def start_transient_analysis(self, stop_max_clock: bool = True) -> TransientMetrics:

            ## Istanzio la classe per raccogliere le metriche
            transient_metrics = self.transient_metrics_class()
            self.metrics = transient_metrics

            ## Campiono il primo arrivo
            self.schedule_scanner_arrival()

            ## Eseguo il loop della simulazione
            while not self.calendar.is_empty():

                ## Seleziono l'evento da simulare
                event_to_process: Event = self.calendar.get_next_event()

                ## Controllo se sono arrivato a MAX_CLOCK e se non devo processare gli eventi
                ## già presenti in EventCalendar ma che avvengono dopo MAX_CLOCK
                if stop_max_clock and event_to_process.time > self.max_clock:
                    break

                assert event_to_process.time >= self.clock, f"Clock decrescente"

                ## Aggiorno il clock
                self.clock = event_to_process.time


                transient_metrics.sample(self.clock)

                ## Processo evento
                self.simulation_step(event_to_process)

            ## Se mi sono fermato a processare gli eventi programmati entro MAX_CLOCK calcolo le metriche finali
            if stop_max_clock:
                self.clock = self.max_clock
                transient_metrics.sample(self.max_clock)
                transient_metrics.finalize(self.max_clock)
            
            return transient_metrics




    def start_infinite_horizon_simulation(self, num_of_batch: int, batch_size: int) -> BatchMetrics:

        ## Istanzio la classe per raccogliere correttamente le metriche
        batch_metrics = self.batch_metrics_class(num_of_batch, batch_size)
        self.metrics = batch_metrics

        continue_simulation = True

        self.max_clock = float("inf") # così l'if di schedule_scanner_arrival è sempre True

        ## Campiono il primo arrivo
        self.schedule_scanner_arrival()

        ## Eseguo il loop della simulazione
        while continue_simulation:

            ## Seleziono l'evento da simulare
            event_to_process: Event = self.calendar.get_next_event()


            assert event_to_process.time >= self.clock, f"Clock decrescente"

            ## Aggiorno il clock
            self.clock = event_to_process.time

            continue_simulation = batch_metrics.update(self.clock)

            ## Processo l'evento
            self.simulation_step(event_to_process)


        return batch_metrics




    def simulation_step(self, event_to_process: Event):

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
                completed_job = self.end_edge_node_service(event_to_process)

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



    def schedule_scanner_arrival(self) -> None:

        ## Seleziono lo stream corretto
        selectStream(Streams.ARRIVAL)

        ## Campiono l'intertempo di arrivo del job
        interval_time_of_arrival = Exponential(1.0 / self.arrival_rate)

        ## Calcolo l'istante di arrivo del job
        time_to_schedule = self.clock + interval_time_of_arrival

        ## Consente di terminare la programmazione di eventi che arrivano dopo MAX_CLOCK
        if time_to_schedule <= self.max_clock:
            self.calendar.schedule_event(time_to_schedule, EventType.EDGE_ARRIVAL)


    def add_job_to_edge_queue(self, job: Job) -> None:

        ## Aggiungo il job alla coda del nodo Edge
        service_time = self.edge_node.append_job(job)

        ## Programmo l'evento nell'EventCalendar
        self.schedule_event(service_time, EventType.EDGE_ENDS)


    def end_edge_node_service(self, event: Event) -> Job:

        ## Termino il servizio del job nel nodo Edge
        completed_job, next_job_service_time = self.edge_node.end_service()

        ## Programmo l'eventuale terminazione del servizio del nuovo job
        self.schedule_event(next_job_service_time, EventType.EDGE_ENDS)
        return completed_job

    def sample_class_change(self) -> bool:

        ## Seleziono lo stream corretto
        selectStream(Streams.CLASS_CHANGE)

        ## Campiono il valore e verifico che sia uguale a 1
        change_class = Bernoulli(self.pc) == 1

        ## Se il valore è uguale a 1 cambio la classe del job in classe C e aggiungo il job al nodo Cloud
        if change_class:
            self.add_job_to_cloud()

        return change_class


    def add_job_to_cloud(self) -> None:

        ## Aggiungo il job nel nodo Cloud
        service_time = self.cloud_node.append_job()

        ## Programmo l'eventuale terminazione del servizio del job
        self.schedule_event(service_time, EventType.CLOUD_ENDS)


    def end_cloud_node_service(self) -> None:

        ## Termino il servizio del job nel nodo Edge
        next_job_service_time = self.cloud_node.end_service()

        ## Programmo l'eventuale terminazione del servizio di un nuovo job
        self.schedule_event(next_job_service_time, EventType.CLOUD_ENDS)



    def schedule_event(self, interval_time: Optional[float], event_type: EventType) -> None:

        ## Se l'intervallo di tempo non è None programmo l'evento
        if interval_time is not None:
            time_to_schedule = self.clock + interval_time
            self.calendar.schedule_event(time_to_schedule, event_type)