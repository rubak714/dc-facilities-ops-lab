"""Tests for the mechanical side: chillers, VFDs and the fan affinity laws."""

import pytest

from dcops import cooling, rounds


def test_chilled_water_delta_t():
    assert cooling.chilled_water_delta_t(15.9, 10.1) == pytest.approx(5.8)
