import pytest

from generators.Streams import Streams
from generators.rngs import plantSeeds
from nodes.CloudNode import CloudNode


CLOUD_STREAMS = Streams.CLOUD_SERVICE
CLOUD_RATE = 1.0 / 0.8

class TestCloudNode:


    # si testa che entra nell'if di append_job
    def test_append_job_tc1(self):
        plantSeeds(123456789)
        cloud_node = CloudNode(CLOUD_STREAMS, CLOUD_RATE)

        service_time = cloud_node.append_job()

        assert service_time > 0.0
        assert cloud_node.jobs_to_serve == 1

    # si testa che non entra nell'if di append_job
    def test_append_job_tc2(self):
        plantSeeds(123456789)
        cloud_node = CloudNode(CLOUD_STREAMS, CLOUD_RATE)

        service_time_1 = cloud_node.append_job()
        service_time_2 = cloud_node.append_job()

        assert service_time_2 is None
        assert cloud_node.jobs_to_serve == 2

    # si testa che entra nell'if di end_service
    def test_end_service_tc1(self):
        plantSeeds(123456789)
        cloud_node = CloudNode(CLOUD_STREAMS, CLOUD_RATE)

        cloud_node.append_job()
        cloud_node.append_job()
        next_service_time = cloud_node.end_service()

        assert next_service_time > 0.0
        assert cloud_node.jobs_to_serve == 1

    # si testa che non entra nell'if di end_service
    def test_end_service_tc2(self):
        plantSeeds(123456789)
        cloud_node = CloudNode(CLOUD_STREAMS, CLOUD_RATE)

        cloud_node.append_job()
        next_service_time = cloud_node.end_service()

        assert next_service_time is None
        assert cloud_node.jobs_to_serve == 0

    # controllo che sample_service_time ritorni un numero maggiore di 0
    def test_sample_service_time(self):
        plantSeeds(123456789)
        cloud_node = CloudNode(CLOUD_STREAMS, CLOUD_RATE)

        cloud_node.append_job()
        service_time = cloud_node.sample_service_time()

        assert service_time > 0.0