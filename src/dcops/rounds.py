"""Daily walkthrough round checker.

A technician walks the site with a clipboard (or a tablet) and writes down
readings: UPS load, battery temperature, generator fuel, supply air, phase
currents. This module checks every reading against its limit and turns the
ones out of range into follow-up items.

The limits are example values for learning. A real site takes them from the
manufacturer documentation and its own SOP.
"""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass
from pathlib import Path

from dcops.data import read_bundled
from dcops.power import current_imbalance_pct

IMBALANCE_LIMIT_PCT = 10.0

LIMITS: dict[tuple[str, str], tuple[float, float, str]] = {
    ("UPS", "Load"): (0, 50, "In 2N each UPS must stay below 50 % so one can carry all load"),
    ("UPS", "Battery temperature"): (15, 27, "Every 10 C above 25 C roughly halves battery life"),
    ("UPS", "Output voltage L1-L2"): (380, 420, "400 V +/- 5 %"),
    ("GEN", "Fuel level"): (75, 100, "Keep enough fuel for the site runtime target"),
    ("GEN", "Coolant heater temperature"): (30, 55, "The heater keeps the engine ready for a fast start"),
    ("GEN", "Starter battery voltage"): (24.0, 28.8, "A weak starter battery means a failed start"),
    ("CRAH", "Supply air temperature"): (16, 21, "Example supply air setpoint band"),
    ("HALL", "Cold aisle inlet temperature"): (18, 27, "ASHRAE recommended range"),
    ("HALL", "Relative humidity"): (20, 70, "Too dry means static, too wet means condensation"),
    ("FD", "Panel status (0 = normal 1 = fault)"): (0, 0, "Any fire panel fault needs follow-up"),
}


@dataclass(frozen=True)
class Finding:
    asset_id: str
    reading: str
    value: str
    limit: str
    why: str

    def to_dict(self) -> dict:
        return asdict(self)


def asset_class(asset_id: str) -> str:
    """UPS-A becomes UPS, SWG-LV-A becomes SWG."""
    return asset_id.split("-")[0]


def load_round(path: str | Path | None = None) -> list[dict]:
    if path is None:
        return read_bundled("walkthrough_round.csv")
    with Path(path).open(newline="") as f:
        return list(csv.DictReader(f))
