# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the RCA meeting packs."""

# Rubaiya's note: An RCA without an owner for each action is just a story. These tests check the
# owners.

import pytest

from dcops import alarms, faults, incidents, rca, simulate


@pytest.mark.parametrize("code", list(faults.CATALOG))
def test_every_fault_has_a_complete_kit(code):
    kit = rca.kit_for(code)
    assert len(kit.five_whys) == 5
    assert kit.fishbone and all(kit.fishbone.values())
    assert kit.smes
    assert all(owner for _, owner in kit.mitigations)


def test_fishbone_is_mermaid():
    text = rca.fishbone_mermaid("HEAD", rca.kit_for("CRAH_TRIP"))
    assert text.startswith("```mermaid\nflowchart LR")
    assert "classDef bone" in text
    assert text.rstrip().endswith("```")


def test_pack_has_the_meeting_parts():
    s = simulate.build_scenario("crah-trip")
    (inc,) = incidents.build_incidents(s, alarms.evaluate(s.rows))
    md = rca.to_markdown(inc)
    for heading in (
        "Who is in the room",
        "Agenda",
        "Facts",
        "Five whys",
        "Fishbone",
        "Mitigations",
    ):
        assert f"## {heading}" in md
    assert "Blameless" in md
    assert "working hypothesis" in md


def test_write_all(tmp_path):
    s = simulate.build_scenario("full-day")
    incs = incidents.build_incidents(s, alarms.evaluate(s.rows))
    paths = rca.write_all(incs, tmp_path)
    assert len(paths) == 3
    assert paths[0].name == "RCA-INC-20261201-01.md"
