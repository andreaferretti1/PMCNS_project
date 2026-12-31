ARRIVAL_RATES : list[float] = [1.4, 1.55] 
PC : list[float] = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8] 

TRANSIENT_CSV: str = f"transient/s4/transient_s4.csv"
INFINITE_CSV: str = f"infinite/s4/infinite_s4.csv"
AUTOCORRELATION_CSV: str = f"autocorrelation/s4/autocorrelation_s4.csv"

DIR_TRANSIENT: str = f"output/transient/s4/"
DIR_INFINITE: str = f"output/infinite/s4/"
DIR_AUTOCORRELATION: str = f"output/autocorrelation/s4/"

MIGLIORATIVO_TRANSIENT_CSV: str = f"transient/migliorativo/s4/transient_s4.csv"
MIGLIORATIVO_INFINITE_CSV: str = f"infinite/migliorativo/s4/infinite_s4.csv"
MIGLIORATIVO_AUTOCORRELATION_CSV: str = f"autocorrelation/migliorativo/s4/autocorrelation_s4.csv"

MIGLIORATIVO_DIR_TRANSIENT: str = f"output/migliorativo/transient/s4/"
MIGLIORATIVO_DIR_INFINITE: str = f"output/migliorativo/infinite/s4/"
MIGLIORATIVO_DIR_AUTOCORRELATION: str = f"output/migliorativo/autocorrelation/s4/"

WARMUP : float = 300000.0

ESCLUSI: list[tuple[float, float]] = [(1.55, 0.8)]