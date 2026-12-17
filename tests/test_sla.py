"""Tests for facility tickets and SLA clocks."""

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
