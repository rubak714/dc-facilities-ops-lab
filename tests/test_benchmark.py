"""Tests for the benchmark. Small seed counts keep them fast."""

import pytest

from dcops import alarms, benchmark


def test_naive_rules_have_no_persistence_and_no_hysteresis():
    rules = benchmark.naive_rules()
    assert len(rules) == len(alarms.default_rules())
    assert all(r.persist == 1 and r.clear is None for r in rules)
