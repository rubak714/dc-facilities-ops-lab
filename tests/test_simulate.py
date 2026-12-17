"""Tests for the telemetry simulator."""

import pytest

from dcops import simulate


@pytest.fixture(scope="module")
def full_day():
    return simulate.build_scenario("full-day")


def test_one_reading_per_minute(full_day):
    assert len(full_day.rows) == 1440
    assert full_day.rows[0]["timestamp"] == "2026-12-01T00:00:00"
    assert full_day.rows[-1]["timestamp"] == "2026-12-01T23:59:00"
