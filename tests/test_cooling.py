# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the cooling maths."""

# Rubaiya's note: Every expected number here, I can work out on paper. That was the rule.

import pytest

from dcops import cooling


def test_heat_load_adds_other_losses():
    assert cooling.heat_load_kw(24, 2) == 26


def test_kw_to_btu_h():
    assert cooling.kw_to_btu_h(1) == pytest.approx(3412.14)


def test_kw_to_tons():
    assert cooling.kw_to_tons(3.517) == pytest.approx(1.0)


def test_airflow_for_12_kw_at_10_k():
    # 12.06 kW / (1.2 x 1.005 x 10) is about 1 m3/s
    assert cooling.required_airflow_m3s(12.06, 10) == pytest.approx(1.0, abs=0.01)


def test_bigger_delta_t_needs_less_air():
    assert cooling.required_airflow_m3s(26, 15) < cooling.required_airflow_m3s(26, 10)


def test_airflow_needs_a_positive_delta_t():
    with pytest.raises(ValueError):
        cooling.required_airflow_m3s(26, 0)


def test_m3s_to_cfm():
    assert cooling.m3s_to_cfm(1) == pytest.approx(2118.88)


def test_four_units_survive_one_failure():
    r = cooling.n_plus_1_check(26, 10, 4)
    assert r.survives_one_unit_failure
    assert r.headroom_after_failure_kw == pytest.approx(4)


def test_three_units_do_not():
    assert not cooling.n_plus_1_check(26, 10, 3).survives_one_unit_failure


def test_n_plus_1_needs_units():
    with pytest.raises(ValueError):
        cooling.n_plus_1_check(26, 10, 0)


def test_units_needed():
    assert cooling.units_needed(26, 10) == 3
    assert cooling.units_needed(30, 10) == 3
    assert cooling.units_needed(0, 10) == 1
    with pytest.raises(ValueError):
        cooling.units_needed(10, 0)


@pytest.mark.parametrize(
    ("temp", "status"), [(17.9, "LOW"), (18, "OK"), (27, "OK"), (27.1, "HIGH")]
)
def test_inlet_status(temp, status):
    assert cooling.inlet_status(temp) == status


def test_dew_point():
    # 22 C at 45 % RH has a dew point close to 9.5 C
    assert cooling.dew_point_c(22, 45) == pytest.approx(9.5, abs=0.3)
    assert cooling.dew_point_c(20, 100) == pytest.approx(20, abs=0.01)
    with pytest.raises(ValueError):
        cooling.dew_point_c(20, 0)
