from abc import ABC, abstractmethod
from collections import deque
from typing import Deque, Optional
from simulator.Job import Job
from nodes.states import ServerState, QueueState


class Node(ABC):

    def __init__(self):
        self.queue: Deque[Job] = deque()
        self.server_state: ServerState = ServerState.IDLE
        self.queue_state: QueueState = QueueState.EMPTY
        self.job_to_serve: Optional[Job] = None


    def append_job(self, job: Job) -> Optional[float]:

        match (self.server_state, self.queue_state):
            case (ServerState.IDLE, QueueState.EMPTY):
                self.job_to_serve = job
                self.server_state = ServerState.BUSY
                return self.sample_service_time()
            case (ServerState.BUSY, QueueState.EMPTY):
                self.queue.append(job)
                self.queue_state = QueueState.NOT_EMPTY
                return None
            case (ServerState.BUSY, QueueState.NOT_EMPTY):
                self.queue.append(job)
                return None
            case _:
                raise ValueError(f"Stato nodo non valido: {(self.server_state, self.queue_state)}")


    def end_service(self) -> tuple[Job, Optional[float]]:

        assert self.server_state == ServerState.BUSY and self.job_to_serve is not None

        completed_job: Job = self.job_to_serve

        match (self.queue_state, len(self.queue)):
            case (QueueState.EMPTY, 0):
                self.server_state = ServerState.IDLE
                self.job_to_serve = None
                return completed_job, None
            case (QueueState.NOT_EMPTY, 1):
                next_job = self.queue.popleft()
                self.queue_state = QueueState.EMPTY
                self.job_to_serve = next_job
                return completed_job, self.sample_service_time()
            case (QueueState.NOT_EMPTY, n) if n > 1:
                next_job = self.queue.popleft()
                self.job_to_serve = next_job
                return completed_job, self.sample_service_time()
            case _:
                raise ValueError(f"Stato non valido al completamento del job: {(self.queue_state, len(self.queue))}")


    @abstractmethod
    def sample_service_time(self) -> float:
        pass