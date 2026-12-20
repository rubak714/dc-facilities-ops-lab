# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for generator fuel. Every expected number can be checked by hand."""

# Rubaiya's note: Half the load is not half the fuel. This file made me believe it.

import pytest

from dcops import generator


def test_rated_kw_uses_power_factor_0_8():
    assert generator.rated_kw(60) == pytest.approx(48.0)


def test_rated_kw_rejects_zero():
    with pytest.raises(ValueError):
        generator.rated_kw(0)


def test_full_load_burn_is_about_13_litres():
    # 0.06 x 48 + 0.21 x 48 = 2.88 + 10.08 = 12.96
    assert generator.fuel_burn_l_per_h(48, 48) == pytest.approx(12.96)


def test_no_load_still_burns_fuel():
    assert generator.fuel_burn_l_per_h(0, 48) == pytest.approx(2.88)


def test_half_load_burns_more_than_half_of_full_load():
    half = generator.fuel_burn_l_per_h(24, 48)
    full = generator.fuel_burn_l_per_h(48, 48)
    assert half == pytest.approx(7.92)
    assert half > full / 2


@pytest.mark.parametrize("load", [-1, 49])
def test_burn_rejects_impossible_loads(load):
    with pytest.raises(ValueError):
        generator.fuel_burn_l_per_h(load, 48)


def test_burn_rejects_zero_rating():
    with pytest.raises(ValueError):
        generator.fuel_burn_l_per_h(10, 0)


def test_runtime_keeps_the_reserve_back():
    # 200 l at 80 %, 10 % reserve: 140 l usable, at 7.92 l/h
    assert generator.runtime_hours(200, 80, 24, 48) == pytest.approx(140 / 7.92)


def test_runtime_is_zero_at_the_reserve_level():
    assert generator.runtime_hours(200, 10, 24, 48) == 0


def test_runtime_is_zero_below_the_reserve_level():
    assert generator.runtime_hours(200, 5, 24, 48) == 0


@pytest.mark.parametrize(
    ("tank", "fuel", "reserve"), [(0, 50, 10), (200, 101, 10), (200, -1, 10), (200, 50, 100)]
)
def test_runtime_rejects_bad_inputs(tank, fuel, reserve):
    with pytest.raises(ValueError):
        generator.runtime_hours(tank, fuel, 24, 48, reserve)


def test_fuel_plan_for_the_lab_site():
    plan = generator.fuel_plan(24, 60, 200, 80, lead_time_h=4)
    assert plan.rated_kw == pytest.approx(48)
    assert plan.loading_pct == pytest.approx(50)
    assert plan.usable_l == pytest.approx(140)
    assert plan.runtime_h == pytest.approx(17.68, abs=0.01)
    assert plan.call_tanker_within_h == pytest.approx(13.68, abs=0.01)
    assert plan.tanker_in_time
    assert plan.warnings == ()


def test_light_load_warns_about_wet_stacking():
    plan = generator.fuel_plan(10, 60, 200, 80, lead_time_h=4)
    assert any("wet stacking" in w for w in plan.warnings)


def test_heavy_load_warns_about_headroom():
    plan = generator.fuel_plan(45, 60, 200, 80, lead_time_h=4)
    assert any("headroom" in w for w in plan.warnings)


def test_low_tank_says_call_the_tanker_now():
    plan = generator.fuel_plan(24, 60, 200, 20, lead_time_h=4)
    assert not plan.tanker_in_time
    assert any("now" in w for w in plan.warnings)


def test_negative_lead_time_is_rejected():
    with pytest.raises(ValueError):
        generator.fuel_plan(24, 60, 200, 80, lead_time_h=-1)


def test_fuel_plan_to_dict_is_json_friendly():
    data = generator.fuel_plan(24, 60, 200, 80, lead_time_h=4).to_dict()
    assert data["tanker_in_time"] is True
    assert data["warnings"] == []
