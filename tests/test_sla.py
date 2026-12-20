# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for facility tickets and SLA clocks."""

# Rubaiya's note: Respond and resolve are two clocks. Easy to mix up, so each gets its own tests.

from datetime import datetime, timedelta

from dcops import alarms, simulate, sla
from dcops.alarms import AlarmEvent

T0 = datetime(2026, 12, 1, 14, 0)


def ev(minute, kind, alarm, sev="CRITICAL"):
    ts = (T0 + timedelta(minutes=minute)).isoformat()
    return AlarmEvent(ts, kind, alarm, sev)


def test_severity_maps_to_priority():
    (t,) = sla.open_tickets([ev(0, "RAISE", "X", "MAJOR")])
    assert t.priority.name == "P2"
    assert t.respond_by == T0 + timedelta(minutes=15)


def test_ticket_closes_when_alarm_clears():
    (t,) = sla.open_tickets([ev(0, "RAISE", "X"), ev(30, "CLEAR", "X")])
    assert t.resolved == T0 + timedelta(minutes=30)
    assert t.state(T0 + timedelta(hours=9)) == "met"


def test_response_clock():
    (t,) = sla.open_tickets([ev(0, "RAISE", "X")], response_minutes=3)
    assert t.response_met() is True
    (slow,) = sla.open_tickets([ev(0, "RAISE", "X")], response_minutes=9)
    assert slow.response_met() is False


def test_states_over_time():
    (t,) = sla.open_tickets([ev(0, "RAISE", "X")])  # P1, 4 h to resolve
    assert t.state(T0 + timedelta(hours=1)) == "on-track"
    assert t.state(T0 + timedelta(hours=3, minutes=30)) == "at-risk"
    assert t.state(T0 + timedelta(hours=5)) == "breached"


def test_late_resolution_is_a_breach():
    (t,) = sla.open_tickets([ev(0, "RAISE", "X"), ev(300, "CLEAR", "X")])
    assert t.state(T0 + timedelta(hours=6)) == "breached"


def test_unanswered_ticket_has_no_response_yet():
    t = sla.Ticket("FAC-1", "X", sla.PRIORITIES["P3"], T0)
    assert t.response_met() is None


def test_queue_order_puts_p1_first():
    tickets = sla.open_tickets([ev(0, "RAISE", "MINOR_THING", "MINOR"), ev(1, "RAISE", "BIG")])
    q = sla.queue(tickets, T0 + timedelta(minutes=5))
    assert [t.alarm for t in q] == ["BIG", "MINOR_THING"]


def test_closed_tickets_leave_the_queue():
    tickets = sla.open_tickets([ev(0, "RAISE", "X"), ev(5, "CLEAR", "X")])
    assert sla.queue(tickets, T0 + timedelta(minutes=10)) == []


def test_ticket_ids_count_up():
    s = simulate.build_scenario("gen-fail")
    tickets = sla.open_tickets(alarms.evaluate(s.rows))
    assert [t.ticket_id for t in tickets][:2] == ["FAC-0001", "FAC-0002"]
    assert all(t.priority.name == "P1" for t in tickets)


def test_humanize():
    assert sla.humanize(timedelta(minutes=125)) == "2 h 05 min"
    assert sla.humanize(timedelta(minutes=7)) == "7 min"
    assert sla.humanize(timedelta(minutes=-15)) == "-15 min"
