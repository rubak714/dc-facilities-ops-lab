# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Daily walkthrough round checker.

A technician walks the site with a clipboard (or a tablet) and writes down
readings: UPS load, battery temperature, generator fuel, supply air, phase
currents. This module checks every reading against its limit and turns the
ones out of range into follow-up items.

The limits are example values for learning. A real site takes them from the
manufacturer documentation and its own SOP.
"""

# Rubaiya's note: A round is the boring walk that catches the exciting fault before it happens.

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
    ("GEN", "Coolant heater temperature"): (
        30,
        55,
        "The heater keeps the engine ready for a fast start",
    ),
    ("GEN", "Starter battery voltage"): (24.0, 28.8, "A weak starter battery means a failed start"),
    ("CRAH", "Supply air temperature"): (16, 21, "Example supply air setpoint band"),
    ("HALL", "Cold aisle inlet temperature"): (18, 27, "ASHRAE recommended range"),
    ("HALL", "Relative humidity"): (20, 70, "Too dry means static, too wet means condensation"),
    ("FD", "Panel status (0 = normal 1 = fault)"): (0, 0, "Any fire panel fault needs follow-up"),
    ("ATS", "Position (1 = normal source)"): (
        1,
        1,
        "An ATS left on the generator side needs a reason in the log",
    ),
    ("TX", "Winding temperature"): (
        0,
        110,
        "Example alarm level for a dry-type transformer, check the nameplate class",
    ),
    ("CH", "Leaving chilled water temperature"): (6, 12, "Example chilled water supply band"),
    ("CH", "Entering chilled water temperature"): (10, 18, "Example chilled water return band"),
    ("VFD", "Output frequency"): (
        20,
        50,
        "Below 20 Hz a fan barely moves air, above 50 Hz is over the motor base speed",
    ),
    ("VFD", "Heatsink temperature"): (
        0,
        70,
        "A hot heatsink usually means dust or a failed drive fan",
    ),
    ("EF", "Vibration velocity"): (
        0,
        4.5,
        "Example limit in the style of ISO 10816 for a small fan",
    ),
}


@dataclass(frozen=True)
class Finding:
    """One reading on the round that is outside its limit."""

    asset_id: str
    reading: str
    value: str
    limit: str
    why: str

    def to_dict(self) -> dict:
        """Turn this into a plain dictionary, ready for JSON."""
        return asdict(self)


def asset_class(asset_id: str) -> str:
    """UPS-A becomes UPS, SWG-LV-A becomes SWG."""
    return asset_id.split("-")[0]


def load_round(path: str | Path | None = None) -> list[dict]:
    """Read the walkthrough readings from a CSV file (or the bundled example)."""
    if path is None:
        return read_bundled("walkthrough_round.csv")
    with Path(path).open(newline="") as f:
        return list(csv.DictReader(f))


def check_round(rows: list[dict]) -> list[Finding]:
    """Every reading out of range, plus phase imbalance per asset."""
    findings: list[Finding] = []
    phases: dict[str, list[float]] = {}
    for r in rows:
        value = float(r["value"])
        if r["reading"].startswith("Phase current"):
            phases.setdefault(r["asset_id"], []).append(value)
            continue
        key = (asset_class(r["asset_id"]), r["reading"])
        if key not in LIMITS:
            continue
        lo, hi, why = LIMITS[key]
        if not lo <= value <= hi:
            unit = r.get("unit", "") or ""
            findings.append(
                Finding(
                    r["asset_id"],
                    r["reading"],
                    f"{value:g} {unit}".strip(),
                    f"{lo:g} to {hi:g}",
                    why,
                )
            )
    for asset, currents in phases.items():
        imbalance = current_imbalance_pct(currents)
        if imbalance > IMBALANCE_LIMIT_PCT:
            findings.append(
                Finding(
                    asset,
                    "Phase current imbalance",
                    f"{imbalance:.1f} %",
                    f"<= {IMBALANCE_LIMIT_PCT:g} %",
                    "Unbalanced phases heat up cables and breakers. Check how the load is spread.",
                )
            )
    return findings
