"""Tests for the mechanical side: chillers, VFDs and the fan affinity laws."""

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
