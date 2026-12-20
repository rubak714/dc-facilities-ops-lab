# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the trend summary."""

# Rubaiya's note: The summary must not invent anything. These tests check that it does not.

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


def test_actions_cover_every_problem(full_day):
    s, ev, st, f, m = full_day
    actions = summary.recommended_actions(m, ev, st, f)
    text = " ".join(actions)
    assert "Cooling ran at N" in text
    assert "generator" in text
    assert "sensor" in text
    assert "CRAH-2" in text
    assert "SWG-LV-A" in text


def test_generator_failure_comes_first():
    s, ev, st, f, m = build("gen-fail")
    actions = summary.recommended_actions(m, ev, st, f)
    assert actions[0].startswith("UPS-A dropped its output")


def test_markdown(full_day):
    s, ev, st, f, m = full_day
    md = summary.to_markdown(s, m, summary.recommended_actions(m, ev, st, f), ev)
    assert md.startswith("# Facilities trend summary")
    assert "| IT power availability | 100.000 % |" in md
    assert "`SENSOR_DISAGREEMENT`" in md


def test_quiet_day_markdown():
    s = simulate.build_scenario("calm-day")
    m = summary.metrics(s, [], [], 100.0, [])
    md = summary.to_markdown(s, m, [], [])
    assert "Enjoy the coffee" in md
    assert "no alarms all day" in md
