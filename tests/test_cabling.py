"""Tests for copper and fibre checks."""

import pytest

from dcops import cabling


def test_copper_inside_limits():
    assert cabling.copper_ok(90, 10) == (True, "channel 100 m")


def test_copper_permanent_link_too_long():
    ok, why = cabling.copper_ok(91, 2)
    assert not ok and "90 m" in why


def test_copper_channel_too_long():
    ok, why = cabling.copper_ok(88, 13)
    assert not ok and "100 m" in why


def test_copper_negative_length():
    with pytest.raises(ValueError):
        cabling.copper_ok(-1, 2)
