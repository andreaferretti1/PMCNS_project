from collections import deque
from typing import Deque, Optional
from generators.Streams import Streams
from generators.rngs import selectStream
from generators.rvgs import Exponential
from simulator.Job import Job, JobClass


class ScalableEdgeNode:

    def __init__(self,
                 streams: tuple[Streams, Streams],
                 service_rates: tuple[float, float],
                 max_servers: int = 6):

        self.streams = streams
        self.service_rates = service_rates
        self.queue: Deque[Job] = deque()
        self.servers = 1
        self.jobs_e_serving = 0
        self.jobs_c_serving = 0
        self.max_servers = max_servers

    @property
    def busy_servers(self) -> int:
        return self.jobs_e_serving + self.jobs_c_serving

    def append_job(self, job: Job) -> Optional[float]:

        # Se il numero di server occupati è minore di quelli attivi metto il job in servizio
        if self.busy_servers < self.servers:
            return self.start_service(job.job_class)

        # Altrimenti lo metto in coda
        self.queue.append(job)
        return None


    def end_service(self, job_class: JobClass) -> Optional[tuple[Job, float]]:
        """
        :param job_class: indica la classe del job
        :return: se è presente un altro job da servire, si restituisce una tupla composta dal nuovo job in servizio e dal tempo di servizio del job
        """

        # Termino il servizio decrementando i contatori opportunamente
        if job_class == JobClass.E:
            self.jobs_e_serving -= 1
        else:
            self.jobs_c_serving -= 1

        return self.start_next_job()


    def start_next_job(self) -> Optional[tuple[Job, float]]:
        """
        :return: se è presente un altro job da servire, si restituisce una tupla composta dal nuovo job in servizio e dal tempo di servizio del job
        """

        # Verifico che la coda non sia vuota e che il numero di server occupati sia minore dei server totali
        if self.queue and self.busy_servers < self.servers:
            job_to_serve = self.queue.popleft()
            return job_to_serve, self.start_service(job_to_serve.job_class)

        return None



    def start_service(self, job_class: JobClass) -> float:
        """
        :param job_class: indica la classe del job che deve entrare in servizio
        :return: tempo di servizio del job
        """
        # Incremento il contatore corretto
        if job_class == JobClass.E:
            self.jobs_e_serving += 1
        else:
            self.jobs_c_serving += 1

        # Campiono il tempo di servizio
        return self.sample_service_time(job_class)



    def sample_service_time(self, job_class: JobClass) -> float:
        """
        :param job_class: indica la classe del job per cui deve essere calcolato il tempo di servizio
        :return: ritorna il tempo di servizio campionato
        """
        # Seleziono lo stream
        selectStream(self.streams[job_class])

        # Campiono il tempo di servizio
        return Exponential(1.0 / self.service_rates[job_class])


    def scale_out(self) -> Optional[tuple[Job, float]]:
        """
        :return: se può essere servito un job ritorna una tupla contenente il job entrato in servizio e il suo tempo di servizio
        """
        # Se ci sono altri server da avviare faccio scale out e verifico se ci sono job in coda da servire
        if self.servers < self.max_servers:
            self.servers += 1
            return self.start_next_job()

        return None


    def scale_in(self) -> bool:
        """
        :return: ritorna un booleano che indica se è stato effettuato scale-in
        """
        # Se ci sono server che non servono alcun job diminuisco il numero di server attivi
        if 1 < self.servers  and self.busy_servers < self.servers:
            self.servers -= 1
            return True

        return False