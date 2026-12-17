"""Tests for generator fuel. Every expected number can be checked by hand."""

import pytest

from dcops import generator


def test_rated_kw_uses_power_factor_0_8():
    assert generator.rated_kw(60) == pytest.approx(48.0)


def test_rated_kw_rejects_zero():
    with pytest.raises(ValueError):
        generator.rated_kw(0)
