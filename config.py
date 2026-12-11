ARRIVAL_RATES : list[float] = [0.2, 0.5, 0.8, 1.0, 1.3, 1.6]
PC : list[float] = [0.4, 0.6, 0.8]

CLASS_E_SERVICE_RATE : float = 1.0/0.5
CLASS_C_SERVICE_RATE : float = 1.0/0.1
EDGE_SERVICE_RATES : tuple[float, float] = (CLASS_E_SERVICE_RATE, CLASS_C_SERVICE_RATE)

CLOUD_SERVICE_RATE : float = 1.0/0.8

MAX_CLOCK : float = 10000.0 # (TODO) DA DECIDERE
NUM_RUNS : int = 10 # (TODO) DA DECIDERE
