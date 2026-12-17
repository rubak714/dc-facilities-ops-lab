"""Tests for the preventive maintenance tracker."""

from datetime import date

import pytest

from dcops import pm

TODAY = date(2026, 12, 1)


@pytest.fixture(scope="module")
def statuses():
    return pm.pm_status(pm.load_register(), TODAY)
