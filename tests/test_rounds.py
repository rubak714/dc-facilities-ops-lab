# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the walkthrough round checker."""

# Rubaiya's note: You can check this 17.1 % phase imbalance with a pencil. I recommend it.

from dcops import rounds


def reading(asset, name, value, unit=""):
    return {"time": "08:00", "asset_id": asset, "reading": name, "value": str(value), "unit": unit}


def test_asset_class():
    assert rounds.asset_class("UPS-A") == "UPS"
    assert rounds.asset_class("SWG-LV-A") == "SWG"


def test_bundled_round_findings():
    findings = rounds.check_round(rounds.load_round())
    found = {(f.asset_id, f.reading) for f in findings}
    assert ("UPS-B", "Battery temperature") in found
    assert ("SWG-LV-A", "Phase current imbalance") in found


def test_reading_inside_limits_is_fine():
    assert rounds.check_round([reading("UPS-A", "Load", 34, "%")]) == []


def test_reading_outside_limits_is_a_finding():
    (f,) = rounds.check_round([reading("GEN-B", "Starter battery voltage", 22.1, "V")])
    assert f.value == "22.1 V"
    assert f.limit == "24 to 28.8"


def test_fire_panel_fault_is_always_a_finding():
    assert rounds.check_round([reading("FD-1", "Panel status (0 = normal 1 = fault)", 1)])


def test_balanced_phases_are_fine():
    rows = [reading("SWG-LV-B", f"Phase current L{i}", 100, "A") for i in (1, 2, 3)]
    assert rounds.check_round(rows) == []


def test_unknown_readings_are_ignored():
    assert rounds.check_round([reading("LIFT-1", "Mood", 3)]) == []


def test_load_round_from_file(tmp_path):
    p = tmp_path / "round.csv"
    p.write_text("time,asset_id,reading,value,unit\n08:00,UPS-A,Load,61,%\n")
    (f,) = rounds.check_round(rounds.load_round(p))
    assert f.to_dict()["asset_id"] == "UPS-A"
