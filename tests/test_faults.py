# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Guard-rail tests: a fault without actions is just a complaint."""

# Rubaiya's note: If a new fault has no safety task, the build fails. I like a strict build.

import pytest

from dcops import alarms, faults, safety, simulate


@pytest.mark.parametrize("fault", list(faults.CATALOG.values()), ids=lambda f: f.code)
def test_every_fault_is_complete(fault):
    assert fault.title and fault.story
    for part in (
        fault.symptoms,
        fault.possible_causes,
        fault.missing_evidence,
        fault.immediate_actions,
        fault.prevention,
    ):
        assert len(part) >= 2
    assert fault.severity in alarms.SEVERITY_RANK
    assert fault.safety_task in safety.TASKS
    assert fault.procedure.endswith(".md")


def test_every_injected_fault_is_in_the_catalogue():
    for name in simulate.SCENARIOS:
        for injected in simulate.build_scenario(name).truth:
            assert injected.code in faults.CATALOG
            assert injected.code in alarms.EXPECTED_ALARMS


def test_get_is_case_insensitive():
    assert faults.get("crah_trip").asset == "CRAH-2"


def test_get_unknown():
    with pytest.raises(KeyError):
        faults.get("GREMLINS")
