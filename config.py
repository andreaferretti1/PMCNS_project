ARRIVAL_RATES : list[float] = [1.4]
PC : list[float] = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]

CLASS_E_SERVICE_RATE : float = 1.0/0.5
CLASS_C_SERVICE_RATE : float = 1.0/0.1
EDGE_SERVICE_RATES : tuple[float, float] = (CLASS_E_SERVICE_RATE, CLASS_C_SERVICE_RATE)

CLOUD_SERVICE_RATE : float = 1.0/0.8

MAX_CLOCK : float = 10000.0 
NUM_RUNS : int = 20 

VALIDATION: bool = True
