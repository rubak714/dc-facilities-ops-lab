# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for build-out planning."""

# Rubaiya's note: At PF 0.85 the kVA limit bites before kW. That one deserved its own test.

import pytest

from dcops import capacity


def plan(units=4, current=27.0, margin=0.10, pf=0.9):
    return capacity.racks_that_fit(
        current_it_kw=current,
        rack_kw=3,
        power_factor=pf,
        ups_kw=36,
        ups_kva=40,
        cooling_unit_kw=10,
        cooling_units=units,
        other_heat_kw=2,
        margin=margin,
    )


def test_cooling_is_the_binding_limit_today():
    p = plan()
    assert p.binding_constraint == "Cooling N+1"
    assert p.new_racks == 0


def test_a_fifth_cooling_unit_frees_one_rack():
    p = plan(units=5)
    assert p.new_racks == 1
    assert p.ups_check_after.survives_single_path_failure


def test_with_plenty_of_cooling_a_poor_power_factor_makes_kva_the_limit():
    assert plan(units=8, pf=0.85).binding_constraint == "UPS kVA"


def test_at_unity_power_factor_the_kw_rating_is_reported():
    p = plan(units=8, pf=1.0)
    assert p.limits_kw["UPS kW"] < p.limits_kw["UPS kVA"]
    assert p.binding_constraint == "UPS kW"


def test_never_negative_racks():
    assert plan(current=40).new_racks == 0


def test_bad_inputs_are_rejected():
    with pytest.raises(ValueError):
        capacity.racks_that_fit(10, 0, 0.9, 36, 40, 10, 4)
    with pytest.raises(ValueError):
        plan(margin=1.0)


def test_serialises_with_the_ups_check():
    d = plan(units=5).to_dict()
    assert d["ups_check_after"]["survives_single_path_failure"] is True
