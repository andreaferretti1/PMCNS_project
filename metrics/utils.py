from scipy import stats
import numpy as np

def compute_confidence_interval(data: list[float], confidence_level = 0.95) -> tuple[float, float, float, float]:

    assert 0 <= confidence_level <= 1

    # Calcolo alpha
    alpha = 1 - confidence_level

    # Calcolo numero dati, media e deviazione standard
    n = len(data)
    mean = np.mean(data)
    std_dev = np.std(data, ddof = 1)

    # Calcolo valore critico della t_student
    critical_value = stats.t.ppf(1 - alpha / 2, df = n-1)

    # Calcolo metà ampiezza dell'intervallo, lower bound e upper bound dell'intervallo
    half_width = critical_value * (std_dev / np.sqrt(n))
    lower_bound = mean - half_width
    upper_bound = mean + half_width

    return mean, half_width, lower_bound, upper_bound



