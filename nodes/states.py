from enum import Enum

class ServerState(Enum):
    BUSY = 1
    IDLE = 2


class QueueState(Enum):
    NOT_EMPTY = 1
    EMPTY = 2