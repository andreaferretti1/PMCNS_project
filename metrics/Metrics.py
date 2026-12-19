import config

from fastdigest import TDigest
from simulator.EventCalendar import EventType
from simulator.Job import Job, JobClass


class Metrics:

    # Metriche raccolte:
    # Tempo di risposta medio sul nodo Edge per le richieste di classe E
    # Utilizzazione media del nodo Edge e del nodo Cloud
    # 90° percentile del tempo di risposta sul nodo Edge per la classe E


    def __init__(self):
        # counter_class_e conta il numero di richieste di classe E
        # sum_class_e_rt mantiene la somma dei tempi di risposta

        self.counter_class_e : int = 0
        self.sum_class_e_rt : float = 0.0

        # total_time tiene traccia di tutto il tempo totale
        # busy_time_edge tiene traccia del tempo in cui il nodo Edge è occupato
        # busy_time_cloud tiene traccia del tempo in cui il nodo Cloud è occupato

        self.total_time : float = 0.0
        self.busy_time_edge : float = 0.0
        self.busy_time_cloud : float = 0.0

        # rt_edge_sketch è uno sketch TDigest per stimare il 90°
        #  percentile del tempo di risposta sul nodo Edge per le richieste di classe E

        self.rt_edge_sketch = TDigest()

        # arrival_time è un dizionario che tiene traccia
        #  del tempo di arrivo di ogni job di classe E, 
        # utilizzando l'id del job come chiave
        # job_in_edge e job_in_cloud tengono traccia del 
        # numero di job attualmente in servizio nei nodi Edge e Cloud
        
        self.arrival_time : dict[int, float] = {}
        self.job_in_edge : int = 0
        self.job_in_cloud : int = 0

        self.pop_edge : float = 0.0
        self.pop_cloud : float = 0.0

        self.edge_tot_compl : int = 0
        self.cloud_tot_compl : int = 0

        self.sum_e_arrival_time : float = 0.0
        self.sum_e_finish_time : float = 0.0

        self.sum_c_arrival_time : float = 0.0
        self.sum_c_finish_time : float = 0.0

        self.sample : float = config.SAMPLE
        self.transient_rt_e : list [tuple[float, float]] = [(0.0, 0.0)]
        self.transient_rt_cloud : list [tuple[float, float]] = [(0.0, 0.0)]
        self.transient_utilization_edge : list [tuple[float, float]] = [(0.0, 0.0)]
        self.transient_utilization_cloud : list [tuple[float, float]] = [(0.0, 0.0)]
        self.transient_percentile_90 :  list [tuple[float, float]] = [(0.0, 0.0)]

    def event(self, event_type : EventType, clock : float, job : Job, change_class : bool = False) -> None:

        self.sample(clock)

        delta_t = clock - self.total_time
        self.pop_edge += self.job_in_edge * delta_t
        self.pop_cloud += self.job_in_cloud * delta_t
        self.add_busy_time(delta_t, self.job_in_edge > 0, self.job_in_cloud > 0)

        match event_type:
            case EventType.EDGE_ARRIVAL:
                self.edge_arrival(clock, job)

            case EventType.EDGE_ENDS:
                self.edge_ends(clock, job, change_class)

            case EventType.CLOUD_ENDS:
                self.cloud_ends(clock)

    def edge_arrival(self, clock : float, job : Job) -> None:

        self.job_in_edge += 1
        self.sum_e_arrival_time += clock
        if job.job_class == JobClass.E:
            self.arrival_time[id(job)] = clock

    def edge_ends(self, clock : float, job : Job, change_class : bool) -> None:

        self.job_in_edge -= 1
        self.sum_e_finish_time += clock
        self.edge_tot_compl += 1
        if job.job_class == JobClass.E:
            arrival_time = self.arrival_time.pop(id(job))
            if change_class:
                self.job_in_cloud += 1
                self.sum_c_arrival_time += clock
            else:
                self.add_response_time_edge(clock - arrival_time)

    def cloud_ends(self, clock : float) -> None:
        self.job_in_cloud -= 1
        self.job_in_edge += 1
        self.sum_c_finish_time += clock
        self.cloud_tot_compl += 1
        self.sum_e_arrival_time += clock
       



    def add_response_time_edge(self, response_time: float):

        self.sum_class_e_rt += response_time
        self.counter_class_e += 1
        self.rt_edge_sketch.update(response_time)

    def mean_response_time_edge(self) -> float:
        
        if self.counter_class_e == 0:
            return 0.0
        
        return self.sum_class_e_rt / self.counter_class_e



    def add_busy_time(self, delta_t : float, busy_edge : bool, busy_cloud : bool):
        
        self.total_time += delta_t

        if busy_edge:
            self.busy_time_edge += delta_t
        if busy_cloud:
            self.busy_time_cloud += delta_t

    def utilization_edge(self) -> float:
        
        if self.total_time == 0.0:
            return 0.0
        
        return self.busy_time_edge / self.total_time

    def utilization_cloud(self) -> float:
        
        if self.total_time == 0.0:
            return 0.0
        
        return self.busy_time_cloud / self.total_time



    def percentile_90_response_time_edge(self) -> float:
        
        if self.counter_class_e == 0:
            return 0.0
        
        return float(self.rt_edge_sketch.quantile(0.90))


    def population_edge(self) -> float:
       
        if self.total_time == 0.0:
            return 0.0
       
        return self.pop_edge / self.total_time

    def population_cloud(self) -> float:
       
        if self.total_time == 0.0:
            return 0.0
       
        return self.pop_cloud / self.total_time

    def population_queue_edge(self) -> float:
       
        if self.total_time == 0.0:
            return 0.0
       
        return (self.pop_edge - self.busy_time_edge) / self.total_time

    def population_queue_cloud(self) -> float:
           
        if self.total_time == 0.0:
            return 0.0
           
        return (self.pop_cloud - self.busy_time_cloud) / self.total_time

    def service_time_edge(self) -> float:

        if self.edge_tot_compl == 0:
            return 0.0

        return self.busy_time_edge / self.edge_tot_compl

    def service_time_cloud(self) -> float:
    
        if self.cloud_tot_compl == 0:
            return 0.0
    
        return self.busy_time_cloud / self.cloud_tot_compl


    def response_time_edge(self) -> float:

        if self.edge_tot_compl == 0:
            return 0.0

        return self.pop_edge / self.edge_tot_compl

    def response_time_cloud(self) -> float:

        if self.cloud_tot_compl == 0:
            return 0.0

        return self.pop_cloud / self.cloud_tot_compl

    def wait_time_edge(self) -> float:

        return self.response_time_edge() - self.service_time_edge()

    def waiting_time_cloud(self) -> float:  
        
        return self.response_time_cloud() - self.service_time_cloud()


    def finalize(self, max_clock: float) -> None:
        self.sample(max_clock)
        
        if max_clock > self.total_time:
            delta_t = max_clock - self.total_time
            self.pop_edge += self.job_in_edge * delta_t
            self.pop_cloud += self.job_in_cloud * delta_t
            self.add_busy_time(delta_t, self.job_in_edge > 0, self.job_in_cloud > 0)


    def sample(self, clock: float) -> None:
        while clock >=  self.sample:
            self.transient_rt_e.append((self.sample, self.mean_response_time_edge()))
            self.transient_rt_cloud.append((self.sample, self.response_time_cloud()))
            self.transient_utilization_edge.append((self.sample, self.utilization_edge()))
            self.transient_utilization_cloud.append((self.sample, self.utilization_cloud()))
            self.transient_percentile_90.append((self.sample, self.percentile_90_response_time_edge()))
            
            self.sample += config.SAMPLE