from dataclasses import dataclass
from enum import IntEnum

class JobClass(IntEnum):
    E = 0
    C = 1


@dataclass
class Job:
    job_class : JobClass

    # arrival_time serve a calcolare il tempo di risposta di un job
    arrival_time : float = 0.0