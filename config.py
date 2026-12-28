ARRIVAL_RATES : list[float] = [] #[0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8] #S3   #[1.4]S2 # [1.4, 1.55] S1/S4
PC : list[float] = [] # [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7] #, 0.8] S2/S4  # [0.4] S1/S3

CLASS_E_SERVICE_RATE : float = 1.0/0.5
CLASS_C_SERVICE_RATE : float = 1.0/0.1
EDGE_SERVICE_RATES : tuple[float, float] = (CLASS_E_SERVICE_RATE, CLASS_C_SERVICE_RATE)

CLOUD_SERVICE_RATE : float = 1.0/0.8

MAX_CLOCK : float = 432000.0 
NUM_RUNS : int = 64 

SEEDS: list[int] = [123456789, 456789123, 789123456,  987654321 ,112334556, 276548233, 721653489, 178493756] 
    
SAMPLE : float = 1000.0
WARMUP : float = 0.0

NUM_BATCHES: int = 128 #1024 #64
BATCH_SIZE: float = 4096.0

TRANSIENT_CSV: str = f""
INFINITE_CSV: str = f""
AUTOCORRELATION_CSV: str = f""

DIR_TRANSIENT: str = f""
DIR_INFINITE: str = f""
DIR_AUTOCORRELATION: str = f""

ESCLUSI: list[tuple[float, float]] = []
