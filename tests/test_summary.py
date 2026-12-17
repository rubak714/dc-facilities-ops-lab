"""Tests for the trend summary."""

from datetime import date

import pytest

from dcops import alarms, pm, rounds, simulate, summary


def build(name):
    s = simulate.build_scenario(name)
    ev = alarms.evaluate(s.rows)
    st = pm.pm_status(pm.load_register(), date(2026, 12, 1))
    f = rounds.check_round(rounds.load_round())
    m = summary.metrics(s, ev, st, pm.compliance_pct(st), f)
    return s, ev, st, f, m


@pytest.fixture(scope="module")
def full_day():
    return build("full-day")


def test_metrics(full_day):
    m = full_day[-1]
    assert m.minutes == 1440
    assert m.it_availability_pct == 100.0
    assert m.redundancy_lost_min == 90
    assert m.on_generator_min == 24
    assert m.alarms_by_severity == {"CRITICAL": 2, "MAJOR": 3, "MINOR": 1}
