"""Tests for the power maths. Every expected number can be checked by hand."""

import math

import pytest

from dcops import power


def test_kva_from_kw_divides_by_power_factor():
    assert power.kva_from_kw(24, 0.9) == pytest.approx(26.667, abs=0.001)


def test_kw_from_kva_is_the_inverse():
    assert power.kw_from_kva(power.kva_from_kw(30, 0.85), 0.85) == pytest.approx(30)
