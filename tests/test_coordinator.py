from unittest.mock import create_autospec, patch, Mock, call

import pytest

from generators.Streams import Streams
from nodes.CloudNode import CloudNode
from nodes.EdgeNode import EdgeNode
from simulator.Coordinator import Coordinator
from simulator.EventCalendar import EventCalendar, EventType


@pytest.fixture
def coordinator():
    coord = Coordinator(max_clock=100.0, arrival_rate=4.0,
                        edge_service_rates=(2.0, 10.0), cloud_service_rate=1.25, pc=0.5)
    coord.calendar   = create_autospec(EventCalendar, instance=True)
    coord.edge_node  = create_autospec(EdgeNode, instance=True)
    coord.cloud_node = create_autospec(CloudNode, instance=True)
    return coord


@patch("simulator.Coordinator.Bernoulli", return_value=1)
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



@patch("simulator.Coordinator.Bernoulli", return_value=0)
@patch("simulator.Coordinator.selectStream")
def test_class_change_verso_cloud_ordine_delle_chiamate(select, bern, coordinator):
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


@patch("simulator.Coordinator.Exponential", return_value=3.0)
@patch("simulator.Coordinator.selectStream")
def test_schedule_scanner_arrival(stream, expo, coordinator):


    manager = Mock()
    manager.attach_mock(stream, "select_stream")
    manager.attach_mock(expo, "bernoulli")
    manager.attach_mock(coordinator.calendar, "calendar")

    scheduled_time = 3.0

    assert manager.mock_calls == [
        call.select_stream(Streams.CLASS_CHANGE),
        call.bernoulli(0.5),
        call.calendar.schedule_event(scheduled_time, EventType.EDGE_ARRIVAL)
    ]


@patch("simulator.Coordinator.Exponential", return_value=3.0)
@patch("simulator.Coordinator.selectStream")
def test_schedule_scanner_arrival_oltre_max_clock(stream, expo, coordinator):
    coordinator.clock = 100

    manager = Mock()
    manager.attach_mock(stream, "select_stream")
    manager.attach_mock(expo, "bernoulli")
    manager.attach_mock(coordinator.calendar, "calendar")



    assert manager.mock_calls == [
        call.select_stream(Streams.CLASS_CHANGE),
        call.bernoulli(0.5)
    ]



def add_job_to_queue
