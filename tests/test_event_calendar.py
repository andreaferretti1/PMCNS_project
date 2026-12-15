import pytest

from simulator.EventCalendar import EventCalendar, EventType

@pytest.mark.parametrize("time", [0.0, 5])
@pytest.mark.parametrize("event_type", list(EventType))
def test_add_event_con_tempo_positivo(time, event_type):
    # Questo test controlla che un evento corretto sia aggiunto correttamente al calendario degli eventi
    calendar: EventCalendar = EventCalendar()
    calendar.schedule_event(time, event_type)

    assert not calendar.is_empty()

    event = calendar.get_next_event()
    assert event.time == time
    assert event.event_type == event_type

@pytest.mark.parametrize("event_type", list(EventType))
def test_add_event_con_tempo_negativo(event_type):
    # Questo test controlla che un evento con tempo negativo non sia aggiunto
    calendar: EventCalendar = EventCalendar()

    with pytest.raises(AssertionError):
        calendar.schedule_event(-0.1, event_type)


@pytest.mark.parametrize("time, expected_order", [(1.0, [1.0, 2.0]), (3.0, [2.0, 3.0])])
def test_schedule_events_su_calendario_non_vuoto(time, expected_order):
    # Questo test controlla che se un evento aggiunto correttamente se il calendario non è vuoto

    calendar: EventCalendar = EventCalendar()
    calendar.schedule_event(2.0, EventType.EDGE_ARRIVAL)
    calendar.schedule_event(time, EventType.EDGE_ARRIVAL)

    assert [calendar.get_next_event().time for _ in range(2)] == expected_order
    assert calendar.is_empty()


def test_schedule_events_con_eventi_con_tempo_uguale():
    # Questo test controlla che il calendario ordini due eventi con tempo uguale secondo l'ordine con cui è stata invocata la schedule_event

    calendar: EventCalendar = EventCalendar()
    calendar.schedule_event(2.0, EventType.EDGE_ARRIVAL)
    calendar.schedule_event(2.0, EventType.EDGE_ENDS)
    calendar.schedule_event(2.0, EventType.CLOUD_ENDS)

    tipi = [calendar.get_next_event().event_type for _ in range(3)]
    assert tipi == [EventType.EDGE_ARRIVAL, EventType.EDGE_ENDS, EventType.CLOUD_ENDS]
    assert calendar.is_empty()



def test_get_next_event_ritorna_il_minimo():
    # Questo test controlla che il calendario ritorni l'evento minimo
    calendar: EventCalendar = EventCalendar()
    calendar.schedule_event(3.0, EventType.EDGE_ARRIVAL)
    calendar.schedule_event(2.0, EventType.EDGE_ARRIVAL)

    assert calendar.get_next_event().time == 2.0



def test_get_next_event_elimina_evento_ritornato():
    # Questo test controlla che il calendario elimini dal min heap l'evento restituito
    calendar: EventCalendar = EventCalendar()
    calendar.schedule_event(3.0, EventType.EDGE_ARRIVAL)

    event = calendar.get_next_event()

    assert calendar.is_empty()

def test_get_next_event_calendario_vuoto():
    # Questo test controlla che venga lanciata IndexError se si estrae un evento dal calendario vuoto
    with pytest.raises(IndexError):
       EventCalendar().get_next_event()

def test_is_empty_su_calendario_nuovo():
    # Questo test controlla che il metodo is_empty restituisca il valore corretto a seconda dello stato del calendario
    assert EventCalendar().is_empty()



