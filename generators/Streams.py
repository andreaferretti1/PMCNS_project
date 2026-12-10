from enum import Enum, auto


class Streams(Enum):
    ARRIVAL = 0
    CLASS_CHANGE = 1
    EDGE_SERVICE = 2
    CLOUD_SERVICE = 3