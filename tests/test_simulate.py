"""Tests for the telemetry simulator."""

import pytest

from dcops import simulate


@pytest.fixture(scope="module")
def full_day():
    return simulate.build_scenario("full-day")
