"""The alarm engine: turn one reading per minute into alarms a human can trust.

Two tricks keep alarms honest, and both come from real BMS practice:

* **Persistence (debounce).** A condition must be true for N readings in a
  row before the alarm raises. One noisy reading is not an emergency.
* **Hysteresis.** Some alarms clear at a different value than they raise.
  The inlet alarm raises above 27 C but only clears below 26 C, so a room
  hovering around 27 C does not flap on and off all morning.
"""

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
    name: str
    severity: str
    persist: int
    check: Check
    advice: str
    clear: Check | None = None  # hysteresis: the alarm only clears when this is true


@dataclass(frozen=True)
class AlarmEvent:
    timestamp: str
    event: str  # RAISE or CLEAR
    alarm: str
    severity: str
    advice: str = ""

    @property
    def clock(self) -> str:
        return self.timestamp[11:16]

    def to_dict(self) -> dict:
        return asdict(self)
