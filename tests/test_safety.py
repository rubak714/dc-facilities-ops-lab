"""Tests for the safety gate. Nobody starts work until every box is ticked."""

import pytest

from dcops import safety
from dcops.safety import SafetyGate, SafetyGateError


def test_five_rules_in_order():
    assert len(safety.FIVE_SAFETY_RULES) == 5
    assert safety.FIVE_SAFETY_RULES[0] == ("Disconnect", "Freischalten")
    assert safety.FIVE_SAFETY_RULES[2][1] == "Spannungsfreiheit feststellen"


def test_every_hazard_has_a_control():
    assert set(safety.HAZARDS) == set(safety.CONTROLS)
