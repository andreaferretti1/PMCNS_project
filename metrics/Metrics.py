import math

class Metrics:

    # Metriche raccolte:
    # Tempo di risposta medio sul nodo Edge per le richieste di classe E
    # 90° percentile del tempo di risposta sul nodo Edge per la classe E
    # Utilizzazione media del nodo Edge e del nodo Cloud

    def __init__(self):
        # counter_class_e conta il numero di richieste di classe E
        # sum_class_e_rt manitene la somma dei tempi di risposta

        self.counter_class_e : int = 0
        self.sum_class_e_rt : int = 0



    def add_response_time_edge(self, response_time: float):

        self.sum_class_e_rt += response_time
        self.counter_class_e += 1



    def mean_response_time_edge(self) -> float:
        
        if self.counter_class_e == 0:
            return 0.0
        
        return self.sum_class_e_rt / self.counter_class_e

