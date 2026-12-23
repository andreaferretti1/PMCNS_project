from unittest.mock import patch

import config
from nodes.CloudNode import CloudNode
from nodes.EdgeNode import EdgeNode
from simulator.Coordinator import Coordinator
from simulator.Job import JobClass


def test_integrazione_deterministica():
    arrivi = iter([1.0, 1.0, 5.0])
    bern = iter([1, 0])
    srv_e = iter([1.5, 0.5])
    srv_c = iter([0.2])
    srv_cloud = iter([1.0])


    # si utilizza servizio_edge per accedere agli attributi di EdgeNode perchè patch sostituisce
    # servizio_edge all'interno ddella classe EdgeNode rendendola un metodo di quella classe
    def servizio_edge(self):
        return next(srv_e if self.queue[0].job_class == JobClass.E else srv_c)

    with (
        patch("simulator.Coordinator.Exponential", lambda m: next(arrivi)),
        patch("simulator.Coordinator.Bernoulli", lambda p: next(bern)),
        patch.object(EdgeNode, "sample_service_time", servizio_edge),
        patch.object(CloudNode, "sample_service_time", lambda self: next(srv_cloud)),
    ):
        c = Coordinator(3.0, 1.0, config.EDGE_SERVICE_RATES, config.CLOUD_SERVICE_RATE, 0.5)
        m = c.start_simulation(stop_max_clock=False)

    assert abs(c.clock - 3.7) < 1e-9
    assert abs(m.mean_response_time_edge() - 1.0) < 1e-9
    assert abs(m.utilization_edge() - 2.2 / 3.7) < 1e-9
    assert abs(m.utilization_cloud() - 1.0 / 3.7) < 1e-9