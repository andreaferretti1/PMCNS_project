from enum import IntEnum


class Streams(IntEnum):
    ARRIVAL = 0
    CLASS_CHANGE = 1
    EDGE_SERVICE_E = 2
    EDGE_SERVICE_C = 3
    CLOUD_SERVICE = 4