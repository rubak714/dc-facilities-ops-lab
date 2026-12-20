# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the safety gate. Nobody starts work until every box is ticked."""

# Rubaiya's note: Rule 2 before rule 1 must fail. The order is the whole point.

import pytest

from dcops import safety
from dcops.safety import SafetyGate, SafetyGateError


def test_five_rules_in_order():
    assert len(safety.FIVE_SAFETY_RULES) == 5
    assert safety.FIVE_SAFETY_RULES[0] == ("Disconnect", "Freischalten")
    assert safety.FIVE_SAFETY_RULES[2][1] == "Spannungsfreiheit feststellen"


def test_every_hazard_has_a_control():
    assert set(safety.HAZARDS) == set(safety.CONTROLS)


def test_every_task_uses_known_hazards():
    for task in safety.TASKS.values():
        assert set(task.hazards) <= set(safety.HAZARDS)
        assert task.ppe


def test_new_gate_is_blocked():
    gate = SafetyGate.for_task("generator-run")
    with pytest.raises(SafetyGateError, match="checklist item"):
        gate.require_cleared()


def test_ticked_gate_without_isolation_is_clear():
    gate = SafetyGate.for_task("generator-run")
    gate.tick_all()
    gate.require_cleared()
    assert gate.cleared


def test_isolation_task_needs_all_five_rules():
    gate = SafetyGate.for_task("breaker-isolation")
    gate.tick_all()
    for n in range(1, 5):
        gate.apply_rule(n)
    with pytest.raises(SafetyGateError, match="4 of 5"):
        gate.require_cleared()
    gate.apply_rule(5)
    assert gate.cleared


def test_rules_cannot_be_skipped():
    gate = SafetyGate.for_task("breaker-isolation")
    gate.apply_rule(1)
    with pytest.raises(SafetyGateError, match="before rule 2"):
        gate.apply_rule(4)


def test_rules_only_apply_to_isolation_tasks():
    with pytest.raises(SafetyGateError):
        SafetyGate.for_task("sensor-check").apply_rule(1)


def test_two_person_tasks_say_so():
    gate = SafetyGate.for_task("ups-battery-inspection")
    assert any("second person" in i.text for i in gate.items)


def test_one_open_item_is_enough_to_block():
    gate = SafetyGate.for_task("sensor-check")
    gate.tick_all()
    gate.items[-1].done = False
    assert not gate.cleared


def test_tick_one_item():
    gate = SafetyGate.for_task("sensor-check")
    gate.tick(0)
    assert gate.items[0].done
    assert len(gate.open_items) == len(gate.items) - 1


def test_stop_work_authority_is_on_every_checklist():
    for key in safety.TASKS:
        assert any("Stop-work" in i.text for i in SafetyGate.for_task(key).items)


def test_unknown_task():
    with pytest.raises(KeyError):
        SafetyGate.for_task("juggling-knives")
