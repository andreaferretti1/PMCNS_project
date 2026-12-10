import math
from datasketches import kll_floats_sketch

class Metrics:

    # Metriche raccolte:
    # Tempo di risposta medio sul nodo Edge per le richieste di classe E
    # Utilizzazione media del nodo Edge e del nodo Cloud
    # 90° percentile del tempo di risposta sul nodo Edge per la classe E


    def __init__(self):
        # counter_class_e conta il numero di richieste di classe E
        # sum_class_e_rt manitene la somma dei tempi di risposta

        self.counter_class_e : int = 0
        self.sum_class_e_rt : int = 0

        # total_time tiene traccia di tutto il tempo totale
        # busy_time_edge tiene traccia del tempo in cui il nodo Edge è occupato
        # busy_time_cloud tiene traccia del tempo in cui il nodo Cloud è occupato

        self.total_time : float = 0.0
        self.busy_time_edge : float = 0.0
        self.busy_time_cloud : float = 0.0

        # rt_edge_sketch è uno sketch KLL per stimare il 90° percentile del tempo di risposta sul nodo Edge per le richieste di classe E

        self.rt_edge_sketch = kll_floats_sketch(k=512)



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
        
        return float(self.rt_edge_sketch.get_quantile(0.90))