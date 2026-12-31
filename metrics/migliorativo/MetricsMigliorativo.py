from metrics.Metrics import Metrics
from simulator.EventCalendar import EventType

class MetricsMigliorativo(Metrics):

    def __init__(self, *args, **args_name):
        self.server_edge : int = 1
        super().__init__(*args, **args_name)

    def reset(self):
        super().reset()
        self.area_busy_edge : float = 0.0
        self.area_active_server_edge : float = 0.0
        self.scaling_counter : int = 0

    def advance_time(self, clock):
        delta_t = clock - self.last_clock
        if delta_t > 0:
            self.area_active_server_edge += self.server_edge * delta_t
            self.area_busy_edge += min(self.job_in_edge, self.server_edge) * delta_t
        super().advance_time(clock)

    def event(self, event_type, clock, job, change_class = False):
        if event_type in (EventType.EDGE_ENDS_E, EventType.EDGE_ENDS_C):
            event_type = EventType.EDGE_ENDS
        super().event(event_type, clock, job, change_class)

    # per le operazioni di scale-in scale-out va chiamata dal coordinator
    def scaled(self, clock, server):
        self.advance_time(clock)
        self.scaling_counter += 1
        self.server_edge = server

    def utilization_edge(self):
        if self.area_active_server_edge == 0.0:
            return 0.0

        return self.area_busy_edge/ self.area_active_server_edge

    def service_time_edge(self):
        if self.edge_tot_compl == 0.0:
            return 0.0
        
        return self.area_busy_edge/ self.edge_tot_compl

    def population_queue_edge(self):
        if self.total_time == 0.0:
            return 0.0

        return (self.pop_edge - self.area_busy_edge) / self.total_time

    # per il numero medio di serventi attivi
    def mean_server_edge(self):
        if self.total_time == 0.0:
            return 0.0
        
        return self.area_active_server_edge / self.total_time

    # per il calcolo della frequenza di operazioni di scaling al minuto
    def scaling_frequency(self):
        if self.total_time == 0.0:
            return 0.0
        
        return 60.0 * self.scaling_ops / self.total_time

    def mean_busy_server(self):
        if self.total_time == 0.0:
            return 0.0
                
        return self.area_busy_edge/ self.total_time