import pytest

from generators.Streams import Streams
from generators.rngs import plantSeeds
from nodes.EdgeNode import EdgeNode
from simulator.Job import Job, JobClass


EDGE_STREAMS = (Streams.EDGE_SERVICE_E, Streams.EDGE_SERVICE_C)
EDGE_RATES = (1.0 / 0.5, 1.0 / 0.1)

class TestEdgeNode:

    # si testa che entra nell'if di append_job
    def test_append_job_tc1(self):
        plantSeeds(123456789)
        edge_node = EdgeNode(EDGE_STREAMS, EDGE_RATES)
        job = Job(JobClass.E)
        service_time = edge_node.append_job(job)

        assert service_time > 0.0
        assert len(edge_node.queue) == 1
        assert edge_node.queue[0] == job

    # si testa che non entra nell'if di append_job
    def test_append_job_tc2(self):
        plantSeeds(123456789)
        edge_node = EdgeNode(EDGE_STREAMS, EDGE_RATES)
        job1 = Job(JobClass.E)
        job2 = Job(JobClass.C)

        edge_node.append_job(job1)
        service_time = edge_node.append_job(job2)

        assert service_time is None
        assert len(edge_node.queue) == 2
        assert list(edge_node.queue) == [job1, job2]

    # si testa che entra nell'if di end_service
    def test_end_service_tc1(self):
        plantSeeds(123456789)
        edge_node = EdgeNode(EDGE_STREAMS, EDGE_RATES)
        job1 = Job(JobClass.E)
        job2 = Job(JobClass.C)

        edge_node.append_job(job1)
        edge_node.append_job(job2)
        completed_job, next_service_time = edge_node.end_service()

        assert completed_job == job1
        assert next_service_time > 0.0
        assert len(edge_node.queue) == 1
        assert edge_node.queue[0] == job2

    # si testa che non entra nell'if di end_service
    def test_end_service_tc2(self):
        plantSeeds(123456789)
        edge_node = EdgeNode(EDGE_STREAMS, EDGE_RATES)
        job = Job(JobClass.E)
        edge_node.append_job(job)
        completed_job, next_service_time = edge_node.end_service()

        assert completed_job == job
        assert next_service_time is None
        assert len(edge_node.queue) == 0

    # controllo che sample_service_time ritorni un numero maggiore di 0
    def test_sample_service_time(self):
        plantSeeds(123456789)
        edge_node = EdgeNode(EDGE_STREAMS, EDGE_RATES)
        job = Job(JobClass.E)
        edge_node.append_job(job)

        service_time = edge_node.sample_service_time()

        assert service_time > 0.0