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
        return f"{minute // 60:02d}:{minute % 60:02d}"

    @property
    def window(self) -> str:
        return f"{self.clock(self.start_minute)} to {self.clock(self.end_minute)}"


@dataclass
class Scenario:
    name: str
    seed: int
    rows: list[dict]
    truth: list[InjectedFault] = field(default_factory=list)
    site: Site = DEFAULT_SITE

    @property
    def start(self) -> datetime:
        return datetime.fromisoformat(self.rows[0]["timestamp"])


def _truth_for(codes: tuple[str, ...]) -> list[InjectedFault]:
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
