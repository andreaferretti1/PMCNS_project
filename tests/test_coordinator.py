from unittest.mock import create_autospec, patch, Mock, call

import pytest

from generators.Streams import Streams
from metrics.Metrics import Metrics
from nodes.CloudNode import CloudNode
from nodes.EdgeNode import EdgeNode
from simulator.Coordinator import Coordinator
from simulator.EventCalendar import Event, EventCalendar, EventType
from simulator.Job import Job, JobClass


@pytest.fixture
def coordinator():
    coord = Coordinator(max_clock = 100.0, arrival_rate = 4.0,
                        edge_service_rates = (2.0, 10.0), cloud_service_rate = 1.25, pc = 0.5)
    coord.calendar   = create_autospec(EventCalendar, instance = True)
    coord.edge_node  = create_autospec(EdgeNode, instance = True)
    coord.cloud_node = create_autospec(CloudNode, instance = True)
    coord.metrics    = create_autospec(Metrics, instance = True)
    return coord


@patch("simulator.Coordinator.Bernoulli", return_value = 1)
@patch("simulator.Coordinator.selectStream")
def test_class_change_verso_cloud_ordine_delle_chiamate(select, bern, coordinator):
    # Questo test controlla che il metodo class_change invochi i metodi corretti se il job diventa di classe C
    coordinator.clock = 2.0
    coordinator.cloud_node.append_job.return_value = 0.9      # il Cloud era vuoto: servizio di 0.9 s

    # Mock padre: raccoglie in ordine le chiamate di tutti i mock collegati
    manager = Mock()
    manager.attach_mock(select, "select_stream")
    manager.attach_mock(bern, "bernoulli")
    manager.attach_mock(coordinator.cloud_node, "cloud")
    manager.attach_mock(coordinator.calendar, "calendar")

    result = coordinator.sample_class_change()

    assert result is True
    assert manager.mock_calls == [
        call.select_stream(Streams.CLASS_CHANGE),
        call.bernoulli(0.5),
        call.cloud.append_job(),
        call.calendar.schedule_event(2.9, EventType.CLOUD_ENDS)
    ]



@patch("simulator.Coordinator.Bernoulli", return_value = 0)
@patch("simulator.Coordinator.selectStream")
def test_class_change_rimane_edge(select, bern, coordinator):
    # Questo test controlla che il metodo class_change invochi i metodi corretti se il job rimane di classe E

    coordinator.clock = 2.0
    coordinator.cloud_node.append_job.return_value = 0.9      # il Cloud era vuoto: servizio di 0.9 s

    # Mock padre: raccoglie in ordine le chiamate di tutti i mock collegati
    manager = Mock()
    manager.attach_mock(select, "select_stream")
    manager.attach_mock(bern, "bernoulli")
    manager.attach_mock(coordinator.cloud_node, "cloud")
    manager.attach_mock(coordinator.calendar, "calendar")

    result = coordinator.sample_class_change()

    assert result is False
    assert manager.mock_calls == [
        call.select_stream(Streams.CLASS_CHANGE),
        call.bernoulli(0.5),
    ]


@patch("simulator.Coordinator.Exponential", return_value = 3.0)
@patch("simulator.Coordinator.selectStream")
def test_schedule_scanner_arrival(stream, expo, coordinator):


    manager = Mock()
    manager.attach_mock(stream, "select_stream")
    manager.attach_mock(expo, "exponential")
    manager.attach_mock(coordinator.calendar, "calendar")

    scheduled_time = 3.0

    coordinator.schedule_scanner_arrival()

    assert manager.mock_calls == [
        call.select_stream(Streams.ARRIVAL),
        call.exponential(0.25),
        call.calendar.schedule_event(scheduled_time, EventType.EDGE_ARRIVAL)
    ]


@patch("simulator.Coordinator.Exponential", return_value=3.0)
@patch("simulator.Coordinator.selectStream")
def test_schedule_scanner_arrival_oltre_max_clock(stream, expo, coordinator):
    coordinator.clock = 100

    manager = Mock()
    manager.attach_mock(stream, "select_stream")
    manager.attach_mock(expo, "exponential")
    manager.attach_mock(coordinator.calendar, "calendar")

    coordinator.schedule_scanner_arrival()

    assert manager.mock_calls == [
        call.select_stream(Streams.ARRIVAL),
        call.exponential(0.25)
    ]


def test_start_simulation_edge_arrival(coordinator):
    # Imposto i valori di ritorno delle prime due chiamate al metodo is_empty del calendario per far terminare
    # il ciclo while del coordinator dopo aver processato il primo evento
    coordinator.calendar.is_empty.side_effect = [False, True]
    coordinator.calendar.get_next_event.return_value = Event(2.0, seq = 0, event_type = EventType.EDGE_ARRIVAL)

    coordinator.schedule_scanner_arrival = Mock()
    coordinator.add_job_to_edge_queue = Mock()
    manager = Mock()

    manager.attach_mock(coordinator.schedule_scanner_arrival, "schedule_scanner_arrival")
    manager.attach_mock(coordinator.add_job_to_edge_queue, "add_job_to_edge_queue")
    manager.attach_mock(coordinator.metrics, "metrics")

    result = coordinator.start_simulation()

    assert result is coordinator.metrics
    assert manager.mock_calls == [
        call.schedule_scanner_arrival(),
        call.schedule_scanner_arrival(),
        call.add_job_to_edge_queue(Job(JobClass.E)),
        call.metrics.event(EventType.EDGE_ARRIVAL, 2.0, Job(JobClass.E))
    ]


@pytest.mark.parametrize("change_class", [True, False])
def test_start_simulation_edge_ends_class_e(coordinator, change_class):
    job = Job(JobClass.E)

    # Imposto i valori di ritorno delle prime due chiamate al metodo is_empty del calendario per far terminare
    # il ciclo while del coordinator dopo aver processato il primo evento
    coordinator.calendar.is_empty.side_effect = [False, True]
    coordinator.calendar.get_next_event.return_value = Event(2.0, seq = 0   , event_type = EventType.EDGE_ENDS)

    coordinator.schedule_scanner_arrival = Mock()
    coordinator.end_edge_node_service = Mock(return_value=job)
    coordinator.sample_class_change = Mock(return_value=change_class)
    manager = Mock()

    manager.attach_mock(coordinator.schedule_scanner_arrival, "schedule_scanner_arrival")
    manager.attach_mock(coordinator.end_edge_node_service, "end_edge_node_service")
    manager.attach_mock(coordinator.sample_class_change, "sample_class_change")
    manager.attach_mock(coordinator.metrics, "metrics")

    coordinator.start_simulation()

    assert manager.mock_calls == [
        call.schedule_scanner_arrival(),
        call.end_edge_node_service(),
        call.sample_class_change(),
        call.metrics.event(EventType.EDGE_ENDS, 2.0, job, change_class),
    ]

def test_start_simulation_edge_ends_class_c(coordinator):
    job = Job(JobClass.C)

    # Imposto i valori di ritorno delle prime due chiamate al metodo is_empty del calendario per far terminare
    # il ciclo while del coordinator dopo aver processato il primo evento
    coordinator.calendar.is_empty.side_effect = [False, True]
    coordinator.calendar.get_next_event.return_value = Event(2.0, seq = 0   , event_type = EventType.EDGE_ENDS)

    coordinator.schedule_scanner_arrival = Mock()
    coordinator.end_edge_node_service = Mock(return_value=job)
    coordinator.sample_class_change = Mock()
    manager = Mock()

    manager.attach_mock(coordinator.schedule_scanner_arrival, "schedule_scanner_arrival")
    manager.attach_mock(coordinator.end_edge_node_service, "end_edge_node_service")
    manager.attach_mock(coordinator.sample_class_change, "sample_class_change")
    manager.attach_mock(coordinator.metrics, "metrics")

    coordinator.start_simulation()

    assert manager.mock_calls == [
        call.schedule_scanner_arrival(),
        call.end_edge_node_service(),
        call.metrics.event(EventType.EDGE_ENDS, 2.0, job,),
    ]


def test_start_simulation_cloud_ends(coordinator):
    # Imposto i valori di ritorno delle prime due chiamate al metodo is_empty del calendario per far terminare
    # il ciclo while del coordinator dopo aver processato il primo evento
    coordinator.calendar.is_empty.side_effect = [False, True]
    coordinator.calendar.get_next_event.return_value = Event(2.0, seq = 0   , event_type = EventType.CLOUD_ENDS)
    
    coordinator.schedule_scanner_arrival = Mock()
    coordinator.end_cloud_node_service = Mock()
    coordinator.add_job_to_edge_queue = Mock()
    manager = Mock()

    manager.attach_mock(coordinator.schedule_scanner_arrival, "schedule_scanner_arrival")
    manager.attach_mock(coordinator.end_cloud_node_service, "end_cloud_node_service")
    manager.attach_mock(coordinator.add_job_to_edge_queue, "add_job_to_edge_queue")
    manager.attach_mock(coordinator.metrics, "metrics")

    coordinator.start_simulation()

    assert manager.mock_calls == [
        call.schedule_scanner_arrival(),
        call.end_cloud_node_service(),
        call.metrics.event(EventType.CLOUD_ENDS, 2.0, Job(JobClass.C)),
        call.add_job_to_edge_queue(Job(JobClass.C)),
    ]