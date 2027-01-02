from typing import Optional

from generators.Streams import Streams
from metrics.migliorativo.BatchMetricsMigliorativo import BatchMetricsMigliorativo         
from metrics.migliorativo.MetricsMigliorativo import MetricsMigliorativo                   
from metrics.migliorativo.TransientMetricsMigliorativo import TransientMetricsMigliorativo  
from nodes.ScalableEdgeNode import ScalableEdgeNode
from nodes.ScalingController import ScalingController
from simulator.Coordinator import Coordinator
from simulator.EventCalendar import EventType, Event
from simulator.Job import Job


class ScalingCoordinator(Coordinator):

    metrics_class = MetricsMigliorativo
    transient_metrics_class = TransientMetricsMigliorativo
    batch_metrics_class = BatchMetricsMigliorativo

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
        self.scaling_controller = ScalingController(self.edge_node)


    def simulation_step(self, event_to_process: Event):
        """
        :param event_to_process: è l'evento da processare
        """

        ## Se l'evento è COOLDOWN_ENDS termino il periodo di cooldown e ritorno
        if event_to_process.event_type == EventType.COOLDOWN_ENDS:
            self.end_cooldown()
            return

        ## Eseguo match-case implementato nella classe padre
        super().simulation_step(event_to_process)

        ## Se event_type è EDGE_ENDS controllo se fare scale in.
        ## Altrimenti, controllo se fare scale out (qui un evento non può essere COOLDOWN_ENDS)
        if event_to_process.event_type == EventType.EDGE_ENDS:
            self.check_scale_in()
        else:
            self.check_scale_out()





    def schedule_event(self, interval_time: Optional[float], event_type: EventType, job: Optional[Job] = None) -> None:
        """
        :param interval_time: è il tempo che intercorre per aspettare che si verifichi l'evento
        :param event_type: è il tipo di evento da programmare
        :param job: è l'eventuale job da aggiungere al payload di Event
        """

        ## Se l'intervallo di tempo non è None programmo l'evento
        if interval_time is not None:
            time_to_schedule = self.clock + interval_time
            self.calendar.schedule_event(time_to_schedule, event_type, job)



    def add_job_to_edge_queue(self, job: Job) -> None:
        """
        :param job: è il job da aggiungere al nodo Edge
        """

        ## Aggiungo il job alla coda del nodo Edge
        service_time = self.edge_node.append_job(job)

        ## Programmo l'evento nell'EventCalendar
        self.schedule_event(service_time, EventType.EDGE_ENDS, job)


    def end_edge_node_service(self, event: Event) -> Job:
        """
        :param event: è l'evento contenente il job da terminare. Serve per accedere alla classe del job
        :return: il job che ha appena terminato il servizio
        """
        completed_job = event.payload

        assert completed_job is not None, f"Completed_job in EDGE_ENDS is None"

        ## Termino il servizio
        job_class = completed_job.job_class
        return_value = self.edge_node.end_service(job_class)

        ## Controllo che return_value non sia None
        if return_value:
            job_to_schedule, service_time = return_value
            self.schedule_event(service_time, EventType.EDGE_ENDS, job_to_schedule)

        return completed_job


    def check_scale_in(self):
        ## Controllo se è necessario fare scale-in
        scale_in = self.scaling_controller.should_scale_in()


        if scale_in:
            ## Faccio scale-in e avvio il periodo di cooldown
            has_scaled = self.edge_node.scale_in()

            ## Se è stato effettuato scale-in avvio il periodo di cooldown
            if has_scaled:
                self.metrics.scaled(self.clock, self.edge_node.servers)
                self.start_cooldown()



    def check_scale_out(self):
        ## Controllo se è necessario fare scale-out
        scale_out = self.scaling_controller.should_scale_out()

        if not scale_out:
            return

        ## Faccio scale-out e avvio il periodo di cooldown
        servers_before = self.edge_node.servers
        return_value = self.edge_node.scale_out()

        if self.edge_node.servers == servers_before:                         # NUOVO
            return
        
        self.metrics.scaled(self.clock, self.edge_node.servers)

        if return_value:
            job_to_schedule, service_time = return_value
            self.schedule_event(service_time, EventType.EDGE_ENDS, job_to_schedule)

        self.start_cooldown()


    def start_cooldown(self):
        ## Imposto il cooldown in ScalingController
        cooldown_time = self.scaling_controller.start_cooldown()

        ## Registro l'evento di terminazione del periodo di cooldown
        self.schedule_event(cooldown_time, EventType.COOLDOWN_ENDS)


    def end_cooldown(self):
        ## Termino il periodo di cooldown
        self.scaling_controller.end_cooldown()