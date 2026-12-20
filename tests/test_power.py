# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the power maths. Every expected number can be checked by hand."""

# Rubaiya's note: The power triangle closes. My lecturer would be proud, or at least relieved.

import math

import pytest

from dcops import power


def test_kva_from_kw_divides_by_power_factor():
    assert power.kva_from_kw(24, 0.9) == pytest.approx(26.667, abs=0.001)


def test_kw_from_kva_is_the_inverse():
    assert power.kw_from_kva(power.kva_from_kw(30, 0.85), 0.85) == pytest.approx(30)


def test_power_triangle_closes():
    s = power.kva_from_kw(24, 0.8)
    q = power.kvar(24, 0.8)
    assert math.hypot(24, q) == pytest.approx(s)
    assert q == pytest.approx(18.0)


def test_unity_power_factor_has_no_reactive_power():
    assert power.kvar(10, 1.0) == pytest.approx(0.0)


@pytest.mark.parametrize("pf", [0, -0.5, 1.2])
def test_power_factor_outside_range_is_rejected(pf):
    with pytest.raises(ValueError):
        power.kva_from_kw(10, pf)


def test_three_phase_current_at_400_v():
    assert power.three_phase_current(26.667, 400) == pytest.approx(38.49, abs=0.01)


def test_single_phase_current_at_230_v():
    assert power.single_phase_current(2.3, 230) == pytest.approx(10.0)


def test_current_needs_a_positive_voltage():
    with pytest.raises(ValueError):
        power.three_phase_current(10, 0)
    with pytest.raises(ValueError):
        power.single_phase_current(10, -230)


@pytest.mark.parametrize(
    ("measured", "ok"), [(400, True), (360, True), (440, True), (359, False), (441, False)]
)
def test_voltage_tolerance_is_plus_minus_ten_percent(measured, ok):
    assert power.voltage_in_tolerance(measured) is ok


def test_ups_survives_a_path_loss_at_normal_load():
    r = power.ups_path_check(24, 0.9, ups_kva=40, ups_kw=36)
    assert r.survives_single_path_failure
    assert r.kw_loading_pct == pytest.approx(66.7)


def test_low_power_factor_makes_kva_the_limit():
    # 34 kW at PF 0.8 is 42.5 kVA, more than the 40 kVA rating
    r = power.ups_path_check(34, 0.8, ups_kva=40, ups_kw=36)
    assert r.limiting_rating == "kVA"
    assert not r.survives_single_path_failure


def test_same_load_fits_at_a_better_power_factor():
    r = power.ups_path_check(34, 0.9, ups_kva=40, ups_kw=36)
    assert r.survives_single_path_failure


def test_kw_is_the_limit_at_high_power_factor():
    assert power.ups_path_check(30, 1.0, ups_kva=40, ups_kw=36).limiting_rating == "kW"


def test_equal_loading_is_reported_as_equal():
    assert power.ups_path_check(36, 0.9, ups_kva=40, ups_kw=36).limiting_rating.startswith(
        "kW and kVA"
    )


def test_ups_ratings_must_be_positive():
    with pytest.raises(ValueError):
        power.ups_path_check(10, 0.9, ups_kva=0, ups_kw=36)


def test_ups_check_serialises():
    assert power.ups_path_check(24, 0.9, 40, 36).to_dict()["load_kva"] == pytest.approx(26.67)


def test_n_has_no_spare():
    r = power.redundancy(10, 3, "N")
    assert r.modules_installed == 3
    assert not r.survives_one_failure(30)


def test_n_plus_1_keeps_full_capacity_after_one_failure():
    r = power.redundancy(10, 3, "N+1")
    assert r.modules_installed == 4
    assert r.after_one_failure_kw == 30
    assert r.survives_one_failure(30)


def test_2n_doubles_everything():
    r = power.redundancy(40, 1, "2n")
    assert r.modules_installed == 2
    assert r.installed_kw == 80
    assert r.after_one_failure_kw == 40


def test_unknown_redundancy_scheme_is_rejected():
    with pytest.raises(ValueError):
        power.redundancy(10, 3, "N+2N")
    with pytest.raises(ValueError):
        power.redundancy(10, 0, "N")


def test_battery_runtime_rough_estimate():
    # 480 V x 7 Ah x 0.8 = 2688 Wh usable; 12 kW / 0.94 = 12.77 kW from the battery
    assert power.battery_runtime_minutes(12, 480, 7) == pytest.approx(12.6, abs=0.1)


def test_more_load_means_less_runtime():
    assert power.battery_runtime_minutes(20, 480, 7) < power.battery_runtime_minutes(10, 480, 7)


def test_battery_runtime_needs_a_load():
    with pytest.raises(ValueError):
        power.battery_runtime_minutes(0, 480, 7)


def test_pue():
    assert power.pue(36, 24) == pytest.approx(1.5)
    with pytest.raises(ValueError):
        power.pue(10, 0)


def test_current_imbalance():
    assert power.current_imbalance_pct([182, 179, 231]) == pytest.approx(17.1, abs=0.1)
    assert power.current_imbalance_pct([100, 100, 100]) == pytest.approx(0.0)
    assert power.current_imbalance_pct([0, 0, 0]) == 0.0
    with pytest.raises(ValueError):
        power.current_imbalance_pct([])
