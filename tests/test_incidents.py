# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the incident writer."""

# Rubaiya's note: There is a test just for "1 minute" vs "1 minutes". Details matter in reports.

from datetime import date

import pytest

from dcops import alarms, incidents, pm, simulate


@pytest.fixture(scope="module")
def full_day():
    s = simulate.build_scenario("full-day")
    ev = alarms.evaluate(s.rows)
    st = pm.pm_status(pm.load_register(), date(2026, 12, 1))
    return s, incidents.build_incidents(s, ev, st)


def test_one_incident_per_fault(full_day):
    s, incs = full_day
    assert [i.fault.code for i in incs] == [f.code for f in s.truth]
    assert incs[0].incident_id == "INC-20261201-01"


def test_incident_only_keeps_its_own_alarms(full_day):
    _, incs = full_day
    crah = incs[0]
    assert {e.alarm for e in crah.events} == {"COOLING_REDUNDANCY_LOST", "INLET_TEMP_HIGH"}
    assert crah.first_alarm.alarm == "COOLING_REDUNDANCY_LOST"


def test_crah_facts_come_from_the_data(full_day):
    facts = " ".join(full_day[1][0].facts)
    assert "from 4 to 3" in facts
    assert "70 minutes before the temperature alarm" in facts


def test_overdue_pm_is_linked(full_day):
    assert [s.task.asset_id for s in full_day[1][0].overdue_pm] == ["CRAH-2"]


def test_utility_loss_facts(full_day):
    facts = " ".join(full_day[1][1].facts)
    assert "lost for 20 minutes" in facts
    assert "stayed powered" in facts


def test_generator_failure_facts():
    s = simulate.build_scenario("gen-fail")
    (inc,) = incidents.build_incidents(s, alarms.evaluate(s.rows))
    facts = " ".join(inc.facts)
    assert "GEN-A never started" in facts
    assert "UPS-B carried" in facts


def test_markdown_keeps_facts_and_causes_apart(full_day):
    s, incs = full_day
    md = incidents.to_markdown(incs[0], s)
    assert md.index("## Facts") < md.index("## Possible causes") < md.index("## Missing evidence")
    assert "```mermaid" in md
    assert "dcops safety crah-filter-change" in md


def test_mermaid_times_have_no_colons(full_day):
    s, incs = full_day
    md = incidents.to_markdown(incs[1], s)
    block = md.split("```mermaid")[1].split("```")[0]
    assert "14.00 :" in block
    assert "14:00" not in block


def test_calm_day_has_no_incidents():
    s = simulate.build_scenario("calm-day")
    assert incidents.build_incidents(s, alarms.evaluate(s.rows)) == []


def test_write_all(tmp_path, full_day):
    s, incs = full_day
    paths = incidents.write_all(incs, s, tmp_path)
    assert [p.name for p in paths][0] == "INC-20261201-01-crah-trip.md"
    assert all(p.read_text().startswith("# INC-") for p in paths)


def test_one_minute_is_not_minutes(full_day):
    facts = " ".join(full_day[1][1].facts)
    assert "on battery for 1 minute," in facts
    assert "minute(s)" not in facts
