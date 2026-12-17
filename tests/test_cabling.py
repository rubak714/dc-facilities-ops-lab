"""Tests for copper and fibre checks."""

import pytest

from dcops import cabling


def test_copper_inside_limits():
    assert cabling.copper_ok(90, 10) == (True, "channel 100 m")
