# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Synthetic building telemetry for one day in the simulated data hall.

One reading per minute (1440 readings), the way a BMS (building management
system) would log it. Faults are injected on purpose, and the simulator
remembers what it broke (the "ground truth"), so the alarm engine can be
scored honestly afterwards.

The power story for path A:

    utility ──► ATS ──► UPS-A ──► PDU-A ──► IT load (shared with path B)
                 ▲        │
    GEN-A ───────┘     battery

When the utility drops, UPS-A carries the load on battery for a few seconds
while GEN-A starts. The ATS then moves path A onto the generator. At one
reading per minute the battery period looks like one minute; on a real site
the generator usually takes the load within seconds.
"""

# Rubaiya's note: My first data hall. It lives in a laptop and it has never once complained about
# the noise.

from __future__ import annotations

import csv
import math
import random
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

from dcops import power
from dcops.site import DEFAULT_SITE, Site

MINUTES_PER_DAY = 24 * 60
DEFAULT_SEED = 7
DEFAULT_START = "2026-12-01T00:00:00"

FIELDS = [
    "timestamp",
    "it_load_kw",
    "ups_a_load_kw",
    "ups_b_load_kw",
    "utility_a_ok",
    "gen_a_running",
    "ats_a_on_gen",
    "ups_a_on_battery",
    "ups_a_battery_pct",
    "ups_a_output_ok",
    "crah_running",
    "crah_fan_pct",
    "inlet_temp_c",
    "supply_air_sensor_c",
    "humidity_pct",
    "gen_a_fuel_pct",
]
_INT_FIELDS = {
    "utility_a_ok",
    "gen_a_running",
    "ats_a_on_gen",
    "ups_a_on_battery",
    "ups_a_output_ok",
    "crah_running",
}

# fault windows, in minutes after midnight
CRAH_TRIP = (6 * 60, 7 * 60 + 30)
UTILITY_LOSS = (14 * 60, 14 * 60 + 20)
SENSOR_DRIFT_START = 18 * 60
ATS_RETRANSFER_DELAY = 5  # wait for a stable grid before moving back
GEN_COOLDOWN = 5  # run unloaded to cool down, then stop

SCENARIOS: dict[str, str] = {
    "calm-day": "Nothing breaks. The alarm engine should stay quiet all day.",
    "crah-trip": "Cooling unit CRAH-2 trips at 06:00 and is back 90 minutes later.",
    "utility-loss": "Grid power on path A drops at 14:00. The generator saves the day.",
    "gen-fail": "Grid power on path A drops and the generator does not start. 2N earns its money.",
    "sensor-drift": "A supply air sensor starts lying at 18:00. The room itself is fine.",
    "full-day": "CRAH trip, utility loss and sensor drift on one busy day. (default)",
}
DEFAULT_SCENARIO = "full-day"

_SCENARIO_FAULTS: dict[str, tuple[str, ...]] = {
    "calm-day": (),
    "crah-trip": ("CRAH_TRIP",),
    "utility-loss": ("UTILITY_LOSS",),
    "gen-fail": ("GEN_FAIL_TO_START",),
    "sensor-drift": ("SENSOR_DRIFT",),
    "full-day": ("CRAH_TRIP", "UTILITY_LOSS", "SENSOR_DRIFT"),
}


@dataclass(frozen=True)
class InjectedFault:
    """What the simulator really broke. The alarm engine never sees this."""

    code: str
    asset: str
    start_minute: int
    end_minute: int

    def clock(self, minute: int) -> str:
        """Turn a minute of the day into HH:MM."""
        return f"{minute // 60:02d}:{minute % 60:02d}"

    @property
    def window(self) -> str:
        """The time window of the fault, like 14:00 to 14:20."""
        return f"{self.clock(self.start_minute)} to {self.clock(self.end_minute)}"


@dataclass
class Scenario:
    """One simulated day: the readings, the seed, and what was really broken."""

    name: str
    seed: int
    rows: list[dict]
    truth: list[InjectedFault] = field(default_factory=list)
    site: Site = DEFAULT_SITE

    @property
    def start(self) -> datetime:
        """The date and time of the first reading."""
        return datetime.fromisoformat(self.rows[0]["timestamp"])


def _truth_for(codes: tuple[str, ...]) -> list[InjectedFault]:
    """Write down what the simulator breaks, so the alarms can be scored later."""
    truth = []
    for code in codes:
        if code == "CRAH_TRIP":
            truth.append(InjectedFault(code, "CRAH-2", *CRAH_TRIP))
        elif code == "UTILITY_LOSS":
            truth.append(InjectedFault(code, "UTILITY-A", *UTILITY_LOSS))
        elif code == "GEN_FAIL_TO_START":
            truth.append(InjectedFault(code, "GEN-A", *UTILITY_LOSS))
        elif code == "SENSOR_DRIFT":
            truth.append(InjectedFault(code, "BMS-1", SENSOR_DRIFT_START, MINUTES_PER_DAY - 1))
    return truth


def build_scenario(
    name: str = DEFAULT_SCENARIO,
    seed: int = DEFAULT_SEED,
    start: str = DEFAULT_START,
    site: Site = DEFAULT_SITE,
) -> Scenario:
    """Simulate one day. The same name and seed always give the same day."""
    if name not in SCENARIOS:
        raise KeyError(f"unknown scenario {name!r}, try one of: {', '.join(SCENARIOS)}")
    codes = _SCENARIO_FAULTS[name]
    rng = random.Random(seed)
    t0 = datetime.fromisoformat(start)

    crah_trip = "CRAH_TRIP" in codes
    grid_loss = "UTILITY_LOSS" in codes or "GEN_FAIL_TO_START" in codes
    gen_fails = "GEN_FAIL_TO_START" in codes
    drift = "SENSOR_DRIFT" in codes

    out_start, out_end = UTILITY_LOSS
    retransfer = out_end + ATS_RETRANSFER_DELAY
    gen_stop = retransfer + GEN_COOLDOWN

    rows: list[dict] = []
    fuel = 92.0
    battery = 100.0
    ups_a_up = True
    for minute in range(MINUTES_PER_DAY):
        hour = minute / 60
        it = site.base_it_kw + 3 * math.sin((hour - 9) / 24 * 2 * math.pi) + rng.gauss(0, 0.3)

        # ---- cooling ----
        crah_running = site.crah_installed
        inlet = 22.5 + rng.gauss(0, 0.2)
        if crah_trip:
            trip_start, trip_end = CRAH_TRIP
            if trip_start <= minute < trip_end:
                crah_running -= 1
                inlet += min(6.0, (minute - trip_start) * 0.07)
            elif trip_end <= minute < trip_end + 60:
                inlet += max(0.0, 6.0 - (minute - trip_end) * 0.1)
        # proportional fan control: 50 % at 22 C, +10 % for each degree above
        fan = max(30.0, min(100.0, 50 + 10 * (inlet - 22.0)))

        # ---- power path A ----
        utility_ok = not (grid_loss and out_start <= minute < out_end)
        gen_running = grid_loss and not gen_fails and out_start <= minute < gen_stop
        ats_on_gen = grid_loss and not gen_fails and out_start + 1 <= minute < retransfer
        upstream_ok = utility_ok or ats_on_gen

        if not upstream_ok and ups_a_up:
            runtime = power.battery_runtime_minutes(
                it / 2, site.battery_voltage_v, site.battery_amp_hours
            )
            battery = max(0.0, battery - 100 / runtime)
            if battery <= 0:
                ups_a_up = False  # batteries flat: UPS-A drops its output
        elif upstream_ok:
            if not ups_a_up:
                ups_a_up = True  # rectifier back, UPS restarts its output
            battery = min(100.0, battery + 0.5)
        on_battery = not upstream_ok and ups_a_up

        if gen_running:
            fuel -= 0.08 if ats_on_gen else 0.03
        ups_a, ups_b = (it / 2, it / 2) if ups_a_up else (0.0, it)

        sensor = inlet - site.supply_air_offset_c + rng.gauss(0, 0.1)
        if drift and minute >= SENSOR_DRIFT_START:
            sensor += (minute - SENSOR_DRIFT_START) * 0.02

        rows.append(
            {
                "timestamp": (t0 + timedelta(minutes=minute)).isoformat(),
                "it_load_kw": round(it, 2),
                "ups_a_load_kw": round(ups_a, 2),
                "ups_b_load_kw": round(ups_b, 2),
                "utility_a_ok": int(utility_ok),
                "gen_a_running": int(gen_running),
                "ats_a_on_gen": int(ats_on_gen),
                "ups_a_on_battery": int(on_battery),
                "ups_a_battery_pct": round(battery, 1),
                "ups_a_output_ok": int(ups_a_up),
                "crah_running": crah_running,
                "crah_fan_pct": round(fan, 1),
                "inlet_temp_c": round(inlet, 2),
                "supply_air_sensor_c": round(sensor, 2),
                "humidity_pct": round(45 + rng.gauss(0, 1.5), 1),
                "gen_a_fuel_pct": round(fuel, 2),
            }
        )
    return Scenario(name=name, seed=seed, rows=rows, truth=_truth_for(codes), site=site)


def write_csv(rows: list[dict], path: str | Path) -> Path:
    """Save the readings to a CSV file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return path


def read_csv(path: str | Path) -> list[dict]:
    """Read telemetry back, with numbers as numbers again."""
    with Path(path).open(newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for key in FIELDS[1:]:
            row[key] = int(row[key]) if key in _INT_FIELDS else float(row[key])
    return rows
