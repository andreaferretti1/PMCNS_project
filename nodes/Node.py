from abc import ABC, abstractmethod
from collections import deque
from typing import Deque, Optional

from Job import Job
from generators.Streams import Streams
from generators.rngs import selectStream
from nodes.NodeType import NodeType
from states import *
from generators.rvgs import Exponential


class Node(ABC):

    def __init__(self):
        self.queue: Deque[Job] = deque()
        self.server_state: ServerState = ServerState.IDLE
        self.queue_state: QueueState = QueueState.EMPTY
        self.job_to_serve: Optional[Job] = None


    def append_job(self, job: Job) -> None:

        match (self.server_state, self.queue_state):
            case (ServerState.IDLE, QueueState.EMPTY):
                self.job_to_serve = job
                self.server_state = ServerState.BUSY
            case (ServerState.BUSY, QueueState.EMPTY):
                self.queue.append(job)
                self.queue_state = QueueState.NOT_EMPTY
            case (ServerState.BUSY, QueueState.NOT_EMPTY):
                self.queue.append(job)
            case _:
                raise ValueError(f"Stato nodo non valido: {(self.server_state, self.queue_state)}")






    @abstractmethod
    def sample_service_time(self) -> Optional[tuple[float, Optional[Job]]]:
        pass












#class Node:

    #def __init__(self, service_rate: tuple[float, float] | float, stream: Streams, node_type: NodeType):
        ## service_rate è il tasso di servizio del servente
        ## stream è l'intero che indica lo stream da utilizzare per campionare il tempo di servizio
        ## type indica il tipo di centro (Edge o Cloud)

        self.queue: Deque[] = deque()
        self.service_rate: float = service_rate
        self.stream: Streams = stream
        self.server_state: ServerState = ServerState.IDLE
        self.queue_state: QueueState = QueueState.EMPTY
        self.node_type: NodeType = node_type


    def append_job(self, job) -> None:

        ##TODO(Implementa passaggio job al server nel primo if)

        match (self.server_state, self.queue_state):
            case (ServerState.IDLE, QueueState.EMPTY):
                self.server_state = ServerState.BUSY
            case (ServerState.BUSY, QueueState.EMPTY):
                self.queue.append(job)
                self.queue_state = QueueState.NOT_EMPTY
            case (ServerState.BUSY, QueueState.NOT_EMPTY):
                self.queue.append(job)
            case _:
                raise ValueError(f"Stato nodo non valido: {(self.server_state, self.queue_state)}")



    def service(self) -> Optional[tuple[float, Optional[]]]:

        ##TODO(Implementa come passare i job al servente e distinguere tra classe E e classe C)


        ## Se il servente è vuoto ritorna subito
        if self.server_state == ServerState.IDLE:
            return None

        ## Esegui servizio
        selectStream(self.stream)
        service_time = Exponential(1.0 / self.service_rate)

        ## Controllo stato coda ed effettuo transizione
        match (self.queue_state, len(self.queue)):
            case (QueueState.EMPTY, 0):
                self.server_state = ServerState.IDLE
                return service_time, None
            case (QueueState.NOT_EMPTY, 1):
                next_job = self.queue.popleft()
                self.queue_state = QueueState.EMPTY
                return service_time, next_job
            case (QueueState.NOT_EMPTY, n) if n > 1:
                next_job = self.queue.popleft()
                return service_time, next_job
            case _:
                raise ValueError(f"Stato non valido al completamento del job: {(self.queue_state, len(self.queue))}")