"""Tests for the incident writer."""

from datetime import date

import pytest

from dcops import alarms, incidents, pm, simulate


@pytest.fixture(scope="module")
def full_day():
    s = simulate.build_scenario("full-day")
    ev = alarms.evaluate(s.rows)
    st = pm.pm_status(pm.load_register(), date(2026, 12, 1))
    return s, incidents.build_incidents(s, ev, st)
