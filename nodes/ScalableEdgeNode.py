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

    def append_job(self, job: Job) -> Optional[tuple[JobClass, float]]:

        # Se il numero di server occupati è minore di quelli attivi metto il job in servizio
        if self.busy_servers < self.servers:
            return job.job_class, self.start_service(job.job_class)

        # Altrimenti lo metto in coda
        self.queue.append(job)
        return None


    def end_service(self, job_class: JobClass) -> Optional[tuple[JobClass, float]]:

        # Termino il servizio decrementando i contatori opportunamente
        if job_class == JobClass.E:
            self.jobs_e_serving -= 1
        else:
            self.jobs_c_serving -= 1

        return self.start_next_job()


    def start_next_job(self) -> Optional[tuple[JobClass, float]]:

        # Verifico che la coda non sia vuota e che il numero di server occupati sia minore dei server totali
        if self.queue and self.busy_servers < self.servers:
            job_to_serve = self.queue.popleft()
            return job_to_serve.job_class, self.start_service(job_to_serve.job_class)

        return None




    def start_service(self, job_class: JobClass) -> float:

        # Incremento il contatore corretto
        if job_class == JobClass.E:
            self.jobs_e_serving += 1
        else:
            self.jobs_c_serving += 1

        # Campiono il tempo di servizio
        return self.sample_service_time(job_class)



    def sample_service_time(self, job_class: JobClass) -> float:

        # Seleziono lo stream
        selectStream(self.streams[job_class])

        # Campiono il tempo di servizio
        return Exponential(1.0 / self.service_rates[job_class])


