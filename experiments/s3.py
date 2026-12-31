ARRIVAL_RATES : list[float] = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6] #, 1.7, 1.8] motivare nella relazione
PC : list[float] = [0.4] 

TRANSIENT_CSV: str = f"transient/s3/transient_s3.csv"
INFINITE_CSV: str = f"infinite/s3/infinite_s3.csv"
AUTOCORRELATION_CSV: str = f"autocorrelation/s3/autocorrelation_s3.csv"

DIR_TRANSIENT: str = f"output/transient/s3/"
DIR_INFINITE: str = f"output/infinite/s3/"
DIR_AUTOCORRELATION: str = f"output/autocorrelation/s3/"

MIGLIORATIVO_TRANSIENT_CSV: str = f"transient/migliorativo/s3/transient_s3.csv"
MIGLIORATIVO_INFINITE_CSV: str = f"infinite/migliorativo/s3/infinite_s3.csv"
MIGLIORATIVO_AUTOCORRELATION_CSV: str = f"autocorrelation/migliorativo/s3/autocorrelation_s3.csv"

MIGLIORATIVO_DIR_TRANSIENT: str = f"output/migliorativo/transient/s3/"
MIGLIORATIVO_DIR_INFINITE: str = f"output/migliorativo/infinite/s3/"
MIGLIORATIVO_DIR_AUTOCORRELATION: str = f"output/migliorativo/autocorrelation/s3/"

WARMUP : float = 300000.0