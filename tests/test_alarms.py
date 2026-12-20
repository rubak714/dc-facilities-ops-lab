# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the alarm engine, including the honest score against ground truth."""

# Rubaiya's note: These tests switch hysteresis off on purpose, just to watch the alarm flap.
# Science.

import pytest

from dcops import alarms, simulate


def row(**over):
    base = {
        "timestamp": "2026-12-01T00:00:00",
        "it_load_kw": 24.0,
        "ups_a_load_kw": 12.0,
        "ups_b_load_kw": 12.0,
        "utility_a_ok": 1,
        "gen_a_running": 0,
        "ats_a_on_gen": 0,
        "ups_a_on_battery": 0,
        "ups_a_battery_pct": 100.0,
        "ups_a_output_ok": 1,
        "crah_running": 4,
        "crah_fan_pct": 50.0,
        "inlet_temp_c": 22.5,
        "supply_air_sensor_c": 18.5,
        "humidity_pct": 45.0,
        "gen_a_fuel_pct": 92.0,
    }
    base.update(over)
    return base


def series(temps):
    return [row(timestamp=f"2026-12-01T00:{i:02d}:00", inlet_temp_c=t) for i, t in enumerate(temps)]


def names(events, kind="RAISE"):
    return [e.alarm for e in events if e.event == kind]


def test_a_healthy_reading_raises_nothing():
    assert alarms.evaluate([row()]) == []


def test_one_hot_reading_is_not_an_alarm():
    assert names(alarms.evaluate(series([22, 28, 22, 22]))) == []


def test_three_hot_readings_in_a_row_are():
    assert names(alarms.evaluate(series([22, 28, 28, 28]))) == ["INLET_TEMP_HIGH"]


def test_hysteresis_keeps_the_alarm_up_between_26_and_27():
    ev = alarms.evaluate(series([28, 28, 28, 26.5, 27.5, 26.8, 25.9]))
    assert names(ev) == ["INLET_TEMP_HIGH"]
    assert names(ev, "CLEAR") == ["INLET_TEMP_HIGH"]
    assert ev[-1].clock == "00:06"


def test_without_hysteresis_the_alarm_would_flap():
    rule = next(r for r in alarms.default_rules() if r.name == "INLET_TEMP_HIGH")
    flappy = alarms.Rule(rule.name, rule.severity, 1, rule.check, rule.advice)
    ev = alarms.evaluate(series([28, 26.9, 27.2, 26.9, 27.2]), rules=[flappy])
    assert len(names(ev)) == 3


def test_redundancy_alarm_raises_at_once():
    assert names(alarms.evaluate([row(crah_running=3)])) == ["COOLING_REDUNDANCY_LOST"]


def test_generator_fail_to_start_needs_two_readings():
    one = alarms.evaluate([row(utility_a_ok=0)])
    two = alarms.evaluate([row(utility_a_ok=0), row(utility_a_ok=0)])
    assert "GEN_A_FAIL_TO_START" not in names(one)
    assert "GEN_A_FAIL_TO_START" in names(two)


def test_battery_low_clears_only_above_30_percent():
    readings = [row(ups_a_battery_pct=p) for p in (20, 27, 29, 31)]
    ev = alarms.evaluate(readings)
    assert names(ev) == ["UPS_A_BATTERY_LOW"]
    assert len(names(ev, "CLEAR")) == 1


def test_capacity_warning_needs_five_readings():
    hot = [row(ups_a_load_kw=17, ups_b_load_kw=17)] * 5
    assert "2N_CAPACITY_EXCEEDED" in names(alarms.evaluate(hot))
    assert "2N_CAPACITY_EXCEEDED" not in names(alarms.evaluate(hot[:4]))


def test_humidity_out_of_range():
    assert "HUMIDITY_OUT_OF_RANGE" in names(alarms.evaluate([row(humidity_pct=80)] * 5))


def test_every_rule_has_advice_and_a_known_severity():
    for rule in alarms.default_rules():
        assert rule.advice
        assert rule.severity in alarms.SEVERITY_RANK
        assert rule.persist >= 1


def test_rule_names_are_unique():
    rule_names = [r.name for r in alarms.default_rules()]
    assert len(rule_names) == len(set(rule_names))


def test_still_active_and_minutes_active():
    ev = alarms.evaluate(
        [row(crah_running=3, timestamp=f"2026-12-01T00:0{i}:00") for i in range(5)]
    )
    assert alarms.still_active(ev) == ["COOLING_REDUNDANCY_LOST"]
    assert alarms.minutes_active(ev, "2026-12-01T00:04:00") == {"COOLING_REDUNDANCY_LOST": 5}


def test_minutes_active_for_a_cleared_alarm():
    ev = alarms.evaluate(series([28, 28, 28, 28, 25]))
    assert alarms.minutes_active(ev, "2026-12-01T00:04:00") == {"INLET_TEMP_HIGH": 2}


@pytest.mark.parametrize("name", list(simulate.SCENARIOS))
@pytest.mark.parametrize("seed", [1, 7, 42])
def test_engine_is_perfect_against_ground_truth(name, seed):
    s = simulate.build_scenario(name, seed=seed)
    result = alarms.score(alarms.evaluate(s.rows), s.truth)
    assert result.perfect, result
    assert result.precision == 1.0 and result.recall == 1.0


def test_a_missed_alarm_lowers_recall():
    s = simulate.build_scenario("crah-trip")
    ev = [e for e in alarms.evaluate(s.rows) if e.alarm != "INLET_TEMP_HIGH"]
    result = alarms.score(ev, s.truth)
    assert result.missed == ["INLET_TEMP_HIGH"]
    assert result.recall == 0.5


def test_a_false_alarm_lowers_precision():
    s = simulate.build_scenario("calm-day")
    ev = alarms.evaluate([row(crah_running=3)])
    result = alarms.score(ev, s.truth)
    assert result.false_alarms == ["COOLING_REDUNDANCY_LOST"]
    assert result.precision == 0.0
    assert result.to_dict()["recall"] == 1.0


def test_redundancy_alarm_comes_long_before_the_temperature_alarm():
    ev = alarms.evaluate(simulate.build_scenario("crah-trip").rows)
    first = {e.alarm: e.clock for e in ev if e.event == "RAISE"}
    assert first["COOLING_REDUNDANCY_LOST"] == "06:00"
    assert first["INLET_TEMP_HIGH"] > "07:00"
