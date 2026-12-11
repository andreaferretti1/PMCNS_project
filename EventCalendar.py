from dataclasses import dataclass, field
from enum import Enum
from typing import Any, List
import heapq


class EventType(Enum):
    EDGE_ARRIVAL = 0
    EDGE_ENDS = 1
    CLOUD_ENDS = 2


@dataclass(order=True)
class Event:
    time: float
    seq: int
    event_type: EventType = field(compare = False)
    payload: Any = field(default = None, compare = False)


class EventCalendar:

    def __init__(self):
        self.events: List[Event] = []
        self.seq: int = 0


    def schedule_event(self,
                       time: float,
                       event_type: EventType,
                       payload: Any = None) -> None:

        if time is None:
            return

        event = Event(time = time, seq = self.seq, event_type = event_type, payload = payload)
        self.seq += 1

        heapq.heappush(self.events, event)

    def get_next_event(self) -> Event:

        return heapq.heappop(self.events)

    def is_empty(self) -> bool:
        return len(self.events) == 0

