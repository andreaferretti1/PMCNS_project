from dataclasses import dataclass, field
from enum import Enum
from typing import List
import heapq


class EventType(Enum):
    EDGE_ARRIVAL = 0
    EDGE_ENDS = 1
    CLOUD_ENDS = 2
    EDGE_ENDS_E = 3
    EDGE_ENDS_C = 4
    COOLDOWN_ENDS = 5


@dataclass(order=True)
class Event:
    time: float
    seq: int
    event_type: EventType = field(compare = False)


class EventCalendar:

    def __init__(self):
        self.events: List[Event] = []
        self.seq: int = 0


    def schedule_event(self,
                       time: float,
                       event_type: EventType) -> None:

        assert time >= 0

        event = Event(time = time, seq = self.seq, event_type = event_type)
        self.seq += 1

        heapq.heappush(self.events, event)

    def get_next_event(self) -> Event:

        return heapq.heappop(self.events)

    def is_empty(self) -> bool:
        return len(self.events) == 0