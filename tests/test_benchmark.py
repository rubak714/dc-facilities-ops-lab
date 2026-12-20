# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the benchmark. Small seed counts keep them fast."""

# Rubaiya's note: If a number goes in the README, a test stands behind it.

import pytest

from dcops import alarms, benchmark


def test_naive_rules_have_no_persistence_and_no_hysteresis():
    rules = benchmark.naive_rules()
    assert len(rules) == len(alarms.default_rules())
    assert all(r.persist == 1 and r.clear is None for r in rules)


def test_engine_misses_nothing_on_the_full_day():
    r = benchmark.run_scenario("full-day", seeds=5)
    assert r.engine_missed == 0
    assert r.engine_false == 0
    assert r.engine_raised == r.expected


def test_engine_is_quieter_than_naive_on_the_full_day():
    r = benchmark.run_scenario("full-day", seeds=5)
    assert r.naive_raised > r.engine_raised
    assert r.noise_cut_pct > 30


def test_calm_day_has_no_alarms_and_no_noise_cut():
    r = benchmark.run_scenario("calm-day", seeds=2)
    assert r.naive_raised == 0
    assert r.noise_cut_pct == 0


def test_run_scenario_needs_a_seed():
    with pytest.raises(ValueError):
        benchmark.run_scenario("full-day", seeds=0)


def test_run_all_covers_every_scenario():
    names = [r.scenario for r in benchmark.run_all(seeds=1)]
    assert names == list(benchmark.simulate.SCENARIOS)


def test_drift_is_found_within_about_two_hours():
    minutes = benchmark.drift_detection_minutes(seeds=5)
    assert len(minutes) == 5
    assert all(60 < m < 150 for m in minutes)


def test_drift_detection_needs_a_seed():
    with pytest.raises(ValueError):
        benchmark.drift_detection_minutes(seeds=0)


def test_to_dict_rounds_the_noise_cut():
    data = benchmark.run_scenario("crah-trip", seeds=2).to_dict()
    assert data["noise_cut_pct"] == round(data["noise_cut_pct"], 1)


def test_markdown_has_a_row_per_scenario():
    results = benchmark.run_all(seeds=1)
    md = benchmark.to_markdown(results, [110])
    assert md.startswith("# Alarm engine benchmark")
    assert md.count("\n| ") == len(results) + 1
    assert "110 on average" in md
