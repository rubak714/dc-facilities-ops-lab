# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the mechanical side: chillers, VFDs and the fan affinity laws."""

# Rubaiya's note: Chillers and VFDs are the part I most want to see in real life.

import pytest

from dcops import cooling, rounds


def test_chilled_water_delta_t():
    assert cooling.chilled_water_delta_t(15.9, 10.1) == pytest.approx(5.8)


def test_chiller_load():
    # 2 l/s warming up by 6 K carries about 50 kW
    assert cooling.chiller_load_kw(2, 6) == pytest.approx(50.2, abs=0.1)
    with pytest.raises(ValueError):
        cooling.chiller_load_kw(-1, 5)


def test_affinity_laws():
    law = cooling.fan_affinity(0.8)
    assert law["flow"] == pytest.approx(0.8)
    assert law["pressure"] == pytest.approx(0.64)
    assert law["power"] == pytest.approx(0.512)
    with pytest.raises(ValueError):
        cooling.fan_affinity(-0.1)


def test_vfd_speed_ratio():
    assert cooling.vfd_speed_ratio(40) == pytest.approx(0.8)
    assert cooling.vfd_speed_ratio(30, base_hz=60) == pytest.approx(0.5)
    with pytest.raises(ValueError):
        cooling.vfd_speed_ratio(40, base_hz=0)


def test_round_covers_mechanical_plant():
    found = {(f.asset_id, f.reading) for f in rounds.check_round(rounds.load_round())}
    assert ("VFD-AHU-1", "Heatsink temperature") in found
    assert ("GEN-B", "Starter battery voltage") in found
    assert ("CH-1", "Leaving chilled water temperature") not in found


def test_ats_left_on_generator_is_a_finding():
    row = {"asset_id": "ATS-B", "reading": "Position (1 = normal source)", "value": "2", "unit": ""}
    assert rounds.check_round([row])


def test_four_fans_at_75_percent_use_44_percent_less_power():
    r = cooling.spread_fan_power(3, 4)
    assert r["speed"] == pytest.approx(0.75)
    assert r["power_ratio"] == pytest.approx(0.5625)
    assert r["saving_pct"] == pytest.approx(43.75)


def test_no_spare_fan_means_no_saving():
    assert cooling.spread_fan_power(3, 3)["saving_pct"] == pytest.approx(0)


@pytest.mark.parametrize(("needed", "running"), [(0, 4), (3, 2)])
def test_spread_fan_power_rejects_impossible_counts(needed, running):
    with pytest.raises(ValueError):
        cooling.spread_fan_power(needed, running)
