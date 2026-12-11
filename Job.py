from dataclasses import dataclass
from enum import Enum

class JobClass(Enum):
    Class_E = 0
    Class_C = 1


@dataclass
class Job:

    job_class : JobClass
