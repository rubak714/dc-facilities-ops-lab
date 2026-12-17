"""Tests for the RCA meeting packs."""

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
