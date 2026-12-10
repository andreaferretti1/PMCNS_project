from collections import deque
from typing import Deque, Optional
from generators.Streams import Streams
from generators.rngs import selectStream
from nodes.NodeType import NodeType
from states import *
from generators.rvgs import Exponential



class Node:

    def __init__(self, service_rate: float, stream: Streams, node_type: NodeType):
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

        if self.server_state == ServerState.IDLE and self.queue_state == QueueState.EMPTY:
            self.server_state = ServerState.BUSY
        elif self.server_state == ServerState.BUSY and self.queue_state == QueueState.EMPTY:
            self.queue.append(job)
            self.queue_state = QueueState.NOT_EMPTY
        else:
            self.queue.append(job)


    def service(self) -> Optional[float]:

        ##TODO(Implementa come passare i job al servente e distinguere tra classe E e classe C)


        ## Se il servente è vuoto ritorna subito
        if self.server_state == ServerState.IDLE:
            return None

        ## Esegui servizio
        selectStream(self.stream)
        service_time = Exponential(1.0 / self.service_rate)

        ## Controllo stato coda ed effettuo transizione
        if self.queue_state == QueueState.EMPTY:
            self.server_state = ServerState.IDLE
        elif len(self.queue) == 1:
            self.server_state = ServerState.BUSY
            self.queue.popleft()
            self.queue_state = QueueState.EMPTY
        else:
            self.queue.popleft()


        return service_time