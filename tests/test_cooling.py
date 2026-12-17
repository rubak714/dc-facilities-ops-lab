"""Tests for the cooling maths."""

import pytest

from dcops import cooling


def test_heat_load_adds_other_losses():
    assert cooling.heat_load_kw(24, 2) == 26


def test_kw_to_btu_h():
    assert cooling.kw_to_btu_h(1) == pytest.approx(3412.14)
