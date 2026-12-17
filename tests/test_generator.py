"""Tests for generator fuel. Every expected number can be checked by hand."""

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
