import pytest

from generators.Streams import Streams
from generators.rngs import plantSeeds
from nodes.ScalableEdgeNode import ScalableEdgeNode
from simulator.Job import Job, JobClass


EDGE_STREAMS = (Streams.EDGE_SERVICE_E, Streams.EDGE_SERVICE_C)
EDGE_RATES = (1.0 / 0.5, 1.0 / 0.1)

@pytest.fixture
def node():
    plantSeeds(123456789)
    return ScalableEdgeNode(EDGE_STREAMS, EDGE_RATES)


#EDGE_ARRIVAL e CLOUD_ENDS

@pytest.mark.parametrize("job_class, e_attesi, c_attesi", [(JobClass.E, 1, 0),(JobClass.C, 0, 1)])
def test_arrivo_con_servente_libero(node, job_class, e_attesi, c_attesi):
    service_time = node.append_job(Job(job_class))

    assert service_time > 0.0
    assert node.jobs_e_serving == e_attesi
    assert node.jobs_c_serving == c_attesi
    assert len(node.queue) == 0

def test_arrivo_con_serventi_occupati(node):
    node.append_job(Job(JobClass.E))
    queue = Job(JobClass.C)

    assert node.append_job(queue) is None
    assert node.jobs_e_serving == 1
    assert node.jobs_c_serving == 0
    assert list(node.queue) == [queue]


#EDGE_ENDS

@pytest.mark.parametrize("job_class", [JobClass.E, JobClass.C])
def test_fine_servizio_con_coda_vuota(node, job_class):
    node.append_job(Job(job_class))

    assert node.end_service(job_class) is None
    assert node.jobs_e_serving == 0
    assert node.jobs_c_serving == 0

@pytest.mark.parametrize("finished_class, next_class, expected_e, expected_c", [(JobClass.E, JobClass.E, 1, 0), (JobClass.E, JobClass.C, 0, 1), (JobClass.C, JobClass.E, 1, 0), (JobClass.C, JobClass.C, 0, 1)])
def test_fine_servizio_con_coda_non_vuota(node, finished_class, next_class, expected_e, expected_c):
    node.append_job(Job(finished_class))
    queued_job = Job(next_class)
    node.append_job(queued_job)

    started_job, service_time = node.end_service(finished_class)

    assert started_job is queued_job
    assert service_time > 0.0
    assert node.jobs_e_serving == expected_e
    assert node.jobs_c_serving == expected_c
    assert len(node.queue) == 0

def test_servizio_parallelo_e_completamento_fuori_ordine(node):
    node.scale_out()
    node.append_job(Job(JobClass.E))
    node.append_job(Job(JobClass.C))
    queued_job = Job(JobClass.E)
    assert node.append_job(queued_job) is None

    started_job, service_time = node.end_service(JobClass.C)

    assert started_job is queued_job
    assert service_time > 0.0
    assert node.jobs_e_serving == 2
    assert node.jobs_c_serving == 0

# SCALE-OUT

def test_scale_out_con_coda(node):
    node.append_job(Job(JobClass.E))
    queued_job = Job(JobClass.C)
    node.append_job(queued_job)

    started_job, service_time = node.scale_out()

    assert started_job is queued_job
    assert service_time > 0.0
    assert node.servers == 2
    assert node.busy_servers == 2

def test_scale_out_completo(node):
    node.max_servers = 1
    node.append_job(Job(JobClass.E))
    queued_job = Job(JobClass.C)
    node.append_job(queued_job)

    assert node.scale_out() is None
    assert node.servers == 1
    assert list(node.queue) == [queued_job]

# SCALE-IN

def test_scale_in_con_servente_libero(node):
    node.scale_out()
    node.append_job(Job(JobClass.E))

    assert node.scale_in() is True
    assert node.servers == 1
    assert node.busy_servers == 1


def test_scale_in_con_serventi_tutti_occupati(node):
    node.scale_out()
    node.append_job(Job(JobClass.E))
    node.append_job(Job(JobClass.C))

    assert node.scale_in() is False
    assert node.servers == 2