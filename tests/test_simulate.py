# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the telemetry simulator."""

# Rubaiya's note: Same seed, same day. Repeatable faults are the kindest faults.

import pytest

from dcops import simulate


@pytest.fixture(scope="module")
def full_day():
    return simulate.build_scenario("full-day")


def test_one_reading_per_minute(full_day):
    assert len(full_day.rows) == 1440
    assert full_day.rows[0]["timestamp"] == "2026-12-01T00:00:00"
    assert full_day.rows[-1]["timestamp"] == "2026-12-01T23:59:00"


def test_every_reading_has_every_field(full_day):
    assert all(set(r) == set(simulate.FIELDS) for r in full_day.rows)


def test_same_seed_same_day():
    a = simulate.build_scenario("crah-trip", seed=3).rows
    b = simulate.build_scenario("crah-trip", seed=3).rows
    assert a == b


def test_different_seed_different_noise():
    a = simulate.build_scenario("calm-day", seed=1).rows
    b = simulate.build_scenario("calm-day", seed=2).rows
    assert a != b


def test_unknown_scenario_is_rejected():
    with pytest.raises(KeyError):
        simulate.build_scenario("alien-invasion")


def test_calm_day_has_no_truth_and_no_trouble():
    s = simulate.build_scenario("calm-day")
    assert s.truth == []
    assert all(r["crah_running"] == 4 and r["utility_a_ok"] == 1 for r in s.rows)


def test_full_day_ground_truth(full_day):
    assert [f.code for f in full_day.truth] == ["CRAH_TRIP", "UTILITY_LOSS", "SENSOR_DRIFT"]
    assert full_day.truth[0].window == "06:00 to 07:30"


def test_crah_trip_takes_one_unit_away(full_day):
    assert full_day.rows[6 * 60 + 10]["crah_running"] == 3
    assert full_day.rows[5 * 60]["crah_running"] == 4


def test_inlet_gets_hot_during_the_trip(full_day):
    assert max(r["inlet_temp_c"] for r in full_day.rows[360:450]) > 27


def test_fans_speed_up_when_it_gets_warm(full_day):
    assert full_day.rows[7 * 60 + 20]["crah_fan_pct"] > full_day.rows[5 * 60]["crah_fan_pct"]


def test_generator_sequence(full_day):
    r = full_day.rows
    assert r[840]["utility_a_ok"] == 0 and r[840]["ups_a_on_battery"] == 1
    assert r[841]["ats_a_on_gen"] == 1 and r[841]["ups_a_on_battery"] == 0
    assert r[862]["utility_a_ok"] == 1 and r[862]["ats_a_on_gen"] == 1  # waits for a stable grid
    assert r[866]["ats_a_on_gen"] == 0 and r[866]["gen_a_running"] == 1  # cooling down
    assert r[871]["gen_a_running"] == 0


def test_generator_burns_fuel(full_day):
    assert full_day.rows[-1]["gen_a_fuel_pct"] < full_day.rows[0]["gen_a_fuel_pct"]


def test_load_is_shared_between_paths(full_day):
    r = full_day.rows[100]
    assert r["ups_a_load_kw"] == pytest.approx(r["ups_b_load_kw"])


def test_generator_failure_flattens_the_battery_and_path_b_takes_over():
    rows = simulate.build_scenario("gen-fail").rows
    assert all(r["gen_a_running"] == 0 for r in rows)
    lost = [r for r in rows if r["ups_a_output_ok"] == 0]
    assert 5 <= len(lost) <= 15
    assert all(r["ups_a_load_kw"] == 0 and r["ups_b_load_kw"] > 20 for r in lost)
    assert min(r["ups_a_battery_pct"] for r in rows) == 0


def test_it_load_is_always_carried():
    for name in simulate.SCENARIOS:
        for r in simulate.build_scenario(name).rows:
            assert r["ups_a_load_kw"] + r["ups_b_load_kw"] == pytest.approx(
                r["it_load_kw"], abs=0.02
            )


def test_sensor_drift_only_moves_the_sensor():
    rows = simulate.build_scenario("sensor-drift").rows
    late = rows[-1]
    assert late["supply_air_sensor_c"] - (late["inlet_temp_c"] - 4) > 5
    assert late["inlet_temp_c"] < 24


def test_csv_round_trip(tmp_path, full_day):
    path = simulate.write_csv(full_day.rows, tmp_path / "out" / "t.csv")
    back = simulate.read_csv(path)
    assert back[840]["utility_a_ok"] == 0
    assert isinstance(back[0]["it_load_kw"], float)
    assert back[100]["inlet_temp_c"] == full_day.rows[100]["inlet_temp_c"]
