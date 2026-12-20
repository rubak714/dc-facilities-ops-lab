# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""The alarm engine: turn one reading per minute into alarms a human can trust.

Two tricks keep alarms honest, and both come from real BMS practice:

* **Persistence (debounce).** A condition must be true for N readings in a
  row before the alarm raises. One noisy reading is not an emergency.
* **Hysteresis.** Some alarms clear at a different value than they raise.
  The inlet alarm raises above 27 C but only clears below 26 C, so a room
  hovering around 27 C does not flap on and off all morning.
"""

# Rubaiya's note: Before this file I thought an alarm was just an if statement. Then I met
# flapping.

from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict, dataclass

from dcops.site import DEFAULT_SITE, Site

INLET_HIGH_C = 27.0
INLET_CLEAR_C = 26.0
FUEL_LOW_PCT = 50.0
BATTERY_LOW_PCT = 25.0
BATTERY_CLEAR_PCT = 30.0
CAPACITY_WARN_FRACTION = 0.9  # total load above 90 % of ONE path
SENSOR_DISAGREE_C = 2.0
HUMIDITY_RANGE = (20.0, 70.0)

SEVERITY_RANK = {"CRITICAL": 0, "MAJOR": 1, "MINOR": 2, "INFO": 3}

Check = Callable[[dict], bool]


@dataclass(frozen=True)
class Rule:
    """One alarm rule: what to check, how long it must last, and what to do about it."""

    name: str
    severity: str
    persist: int
    check: Check
    advice: str
    clear: Check | None = None  # hysteresis: the alarm only clears when this is true


@dataclass(frozen=True)
class AlarmEvent:
    """One line in the alarm log: an alarm was raised or cleared at this time."""

    timestamp: str
    event: str  # RAISE or CLEAR
    alarm: str
    severity: str
    advice: str = ""

    @property
    def clock(self) -> str:
        """The time of day as HH:MM, for printing."""
        return self.timestamp[11:16]

    def to_dict(self) -> dict:
        """Turn this into a plain dictionary, ready for JSON."""
        return asdict(self)


def default_rules(site: Site = DEFAULT_SITE) -> list[Rule]:
    """The alarm rules for the simulated hall, worst first."""
    sensor_offset = site.supply_air_offset_c
    return [
        Rule(
            "UTILITY_A_LOST",
            "CRITICAL",
            1,
            lambda r: r["utility_a_ok"] == 0,
            "Grid supply lost on path A. Confirm the generator started and the ATS "
            "transferred. Tell the shift lead and follow EOP-001.",
        ),
        Rule(
            "GEN_A_FAIL_TO_START",
            "CRITICAL",
            2,
            lambda r: r["utility_a_ok"] == 0 and r["gen_a_running"] == 0,
            "Generator did not start. Path A is on battery only. Escalate now and "
            "confirm path B is healthy and can take the whole load.",
        ),
        Rule(
            "UPS_A_ON_BATTERY",
            "CRITICAL",
            1,
            lambda r: r["ups_a_on_battery"] == 1,
            "UPS-A is running on battery. Watch the remaining runtime until the "
            "generator takes the load. Confirm path B is healthy.",
        ),
        Rule(
            "UPS_A_BATTERY_LOW",
            "CRITICAL",
            1,
            lambda r: r["ups_a_battery_pct"] < BATTERY_LOW_PCT,
            "UPS-A battery charge is low. If the supply does not come back, UPS-A "
            "will drop its output. Prepare for path A loss.",
            clear=lambda r: r["ups_a_battery_pct"] >= BATTERY_CLEAR_PCT,
        ),
        Rule(
            "UPS_A_OUTPUT_LOST",
            "CRITICAL",
            1,
            lambda r: r["ups_a_output_ok"] == 0,
            "Path A no longer feeds the IT load. Everything runs on path B: the site "
            "has no electrical redundancy left. Escalate and protect path B.",
        ),
        Rule(
            "INLET_TEMP_HIGH",
            "MAJOR",
            3,
            lambda r: r["inlet_temp_c"] > INLET_HIGH_C,
            "Server inlet above the ASHRAE recommended 27 C. Check the cooling units, "
            "airflow and blanking panels. Escalate per EOP-002.",
            clear=lambda r: r["inlet_temp_c"] < INLET_CLEAR_C,
        ),
        Rule(
            "COOLING_REDUNDANCY_LOST",
            "MAJOR",
            1,
            lambda r: r["crah_running"] <= site.crah_needed,
            "Cooling is running at N with no spare unit. One more failure and the "
            "hall overheats. Tell the shift lead and check the failed unit.",
        ),
        Rule(
            "GEN_A_ON_LOAD",
            "MAJOR",
            1,
            lambda r: r["ats_a_on_gen"] == 1,
            "Path A is running on the generator. Watch fuel, generator alarms and the "
            "UPS battery recharge.",
        ),
        Rule(
            "GEN_A_FUEL_LOW",
            "MAJOR",
            1,
            lambda r: r["gen_a_fuel_pct"] < FUEL_LOW_PCT,
            "Generator fuel below 50 %. Arrange refuelling per site procedure.",
        ),
        Rule(
            "2N_CAPACITY_EXCEEDED",
            "MAJOR",
            5,
            lambda r: (
                r["ups_a_load_kw"] + r["ups_b_load_kw"] > CAPACITY_WARN_FRACTION * site.ups_kw
            ),
            "Total load is close to the rating of ONE path. If a path fails, the other "
            "could overload. Review capacity before adding racks.",
        ),
        Rule(
            "SENSOR_DISAGREEMENT",
            "MINOR",
            10,
            lambda r: (
                abs((r["inlet_temp_c"] - sensor_offset) - r["supply_air_sensor_c"])
                > SENSOR_DISAGREE_C
            ),
            "The supply air sensor disagrees with the inlet readings. Possible sensor "
            "fault. Check with a calibrated handheld before acting on it.",
        ),
        Rule(
            "HUMIDITY_OUT_OF_RANGE",
            "MINOR",
            5,
            lambda r: not HUMIDITY_RANGE[0] <= r["humidity_pct"] <= HUMIDITY_RANGE[1],
            "Relative humidity outside 20 to 70 %. Too dry means static, too wet "
            "means condensation. Check the humidifier and the dew point.",
        ),
    ]


def evaluate(rows: list[dict], rules: list[Rule] | None = None) -> list[AlarmEvent]:
    """Walk through the readings in time order and raise or clear alarms."""
    rules = default_rules() if rules is None else rules
    streak = {rule.name: 0 for rule in rules}
    active = {rule.name: False for rule in rules}
    events: list[AlarmEvent] = []
    for row in rows:
        for rule in rules:
            if rule.check(row):
                streak[rule.name] += 1
                if streak[rule.name] >= rule.persist and not active[rule.name]:
                    active[rule.name] = True
                    events.append(
                        AlarmEvent(row["timestamp"], "RAISE", rule.name, rule.severity, rule.advice)
                    )
                continue
            streak[rule.name] = 0
            if not active[rule.name]:
                continue
            if rule.clear is not None and not rule.clear(row):
                continue  # inside the hysteresis band: keep the alarm up
            active[rule.name] = False
            events.append(AlarmEvent(row["timestamp"], "CLEAR", rule.name, rule.severity))
    return events


def raised(events: list[AlarmEvent]) -> list[AlarmEvent]:
    """Keep only the RAISE lines from an alarm log."""
    return [e for e in events if e.event == "RAISE"]


def still_active(events: list[AlarmEvent]) -> list[str]:
    """Alarms raised and not cleared by the end of the log."""
    state: dict[str, bool] = {}
    for e in events:
        state[e.alarm] = e.event == "RAISE"
    return [name for name, up in state.items() if up]


def minutes_active(events: list[AlarmEvent], end_timestamp: str) -> dict[str, int]:
    """How long each alarm was up, in minutes, summed over the day."""
    from datetime import datetime

    opened: dict[str, datetime] = {}
    total: dict[str, int] = {}
    for e in events:
        t = datetime.fromisoformat(e.timestamp)
        if e.event == "RAISE":
            opened[e.alarm] = t
        elif e.alarm in opened:
            total[e.alarm] = total.get(e.alarm, 0) + int(
                (t - opened.pop(e.alarm)).total_seconds() // 60
            )
    end = datetime.fromisoformat(end_timestamp)
    for name, t in opened.items():
        total[name] = total.get(name, 0) + int((end - t).total_seconds() // 60) + 1
    return total


# --------------------------------------------------------------------- scoring

EXPECTED_ALARMS: dict[str, set[str]] = {
    "CRAH_TRIP": {"COOLING_REDUNDANCY_LOST", "INLET_TEMP_HIGH"},
    "UTILITY_LOSS": {"UTILITY_A_LOST", "UPS_A_ON_BATTERY", "GEN_A_ON_LOAD"},
    "GEN_FAIL_TO_START": {
        "UTILITY_A_LOST",
        "GEN_A_FAIL_TO_START",
        "UPS_A_ON_BATTERY",
        "UPS_A_BATTERY_LOW",
        "UPS_A_OUTPUT_LOST",
    },
    "SENSOR_DRIFT": {"SENSOR_DISAGREEMENT"},
}


@dataclass(frozen=True)
class Score:
    """How the alarms compare with what really broke: found, missed and false alarms."""

    expected: int
    detected: int
    raised: int
    false_alarms: list[str]
    missed: list[str]

    @property
    def recall(self) -> float:
        """Share of the faults that raised their alarm (1.0 means none were missed)."""
        return 1.0 if self.expected == 0 else self.detected / self.expected

    @property
    def precision(self) -> float:
        """Share of raised alarms that belonged to a real fault (1.0 means no false alarms)."""
        if self.raised == 0:
            return 1.0
        return (self.raised - len(self.false_alarms)) / self.raised

    @property
    def perfect(self) -> bool:
        """True when nothing was missed and nothing was false."""
        return not self.false_alarms and not self.missed

    def to_dict(self) -> dict:
        """Turn this into a plain dictionary, ready for JSON."""
        d = asdict(self)
        d.update(precision=self.precision, recall=self.recall)
        return d


def score(events: list[AlarmEvent], truth: list) -> Score:
    """Compare raised alarms with what the simulator really broke."""
    expected: set[str] = set()
    for fault in truth:
        expected |= EXPECTED_ALARMS.get(fault.code, set())
    up = raised(events)
    names = {e.alarm for e in up}
    false_alarms = sorted(e.alarm for e in up if e.alarm not in expected)
    missed = sorted(expected - names)
    return Score(
        expected=len(expected),
        detected=len(expected & names),
        raised=len(up),
        false_alarms=false_alarms,
        missed=missed,
    )
