# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Low voltage cabling checks: copper and fibre.

Facilities teams also look after the structured cabling that connects the
building systems (BMS controllers, meters, cameras) and often the data
hall. Two rules of thumb do most of the work:

* **Copper (twisted pair):** a channel is at most 100 m, made of a 90 m
  permanent link plus up to 10 m of patch cords (ISO/IEC 11801, TIA-568).
* **Fibre:** add up every loss on the way (fibre length, connectors,
  splices). The total must stay below what the application allows. The
  default per-item losses are the usual TIA-568 maximum values.
"""

# Rubaiya's note: 90 + 10 m. I say it to myself like a phone number now.

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from dcops.data import read_bundled

COPPER_CHANNEL_MAX_M = 100.0
COPPER_PERMANENT_LINK_MAX_M = 90.0

FIBRE_LOSS_DB_PER_KM = {"OM3@850": 3.5, "OM4@850": 3.5, "OS2@1310": 1.0, "OS2@1550": 1.0}
CONNECTOR_PAIR_LOSS_DB = 0.75
SPLICE_LOSS_DB = 0.3


def copper_ok(permanent_link_m: float, patch_cords_m: float) -> tuple[bool, str]:
    """Is a copper channel inside the length rules? Returns (ok, reason)."""
    if permanent_link_m < 0 or patch_cords_m < 0:
        raise ValueError("lengths cannot be negative")
    total = permanent_link_m + patch_cords_m
    if permanent_link_m > COPPER_PERMANENT_LINK_MAX_M:
        return False, f"permanent link {permanent_link_m:g} m is over 90 m"
    if total > COPPER_CHANNEL_MAX_M:
        return False, f"channel {total:g} m is over 100 m"
    return True, f"channel {total:g} m"


def fibre_loss_budget(
    length_m: float,
    fibre: str = "OM4@850",
    connector_pairs: int = 2,
    splices: int = 0,
) -> float:
    """Worst-case insertion loss in dB for a fibre link."""
    if fibre not in FIBRE_LOSS_DB_PER_KM:
        raise KeyError(f"unknown fibre {fibre!r}, try one of: {', '.join(FIBRE_LOSS_DB_PER_KM)}")
    if length_m < 0 or connector_pairs < 0 or splices < 0:
        raise ValueError("lengths and counts cannot be negative")
    return (
        FIBRE_LOSS_DB_PER_KM[fibre] * length_m / 1000
        + connector_pairs * CONNECTOR_PAIR_LOSS_DB
        + splices * SPLICE_LOSS_DB
    )


@dataclass(frozen=True)
class CableResult:
    """The verdict for one tested cable: PASS or FAIL, and why."""

    cable_id: str
    media: str
    verdict: str  # PASS or FAIL
    detail: str


def load_tests(path: str | Path | None = None) -> list[dict]:
    """Read the cable test results from a CSV file (or the bundled example)."""
    if path is None:
        return read_bundled("cable_tests.csv")
    with Path(path).open(newline="") as f:
        return list(csv.DictReader(f))


def check_tests(rows: list[dict]) -> list[CableResult]:
    """Check certification results: copper by length and wiremap, fibre by loss."""
    out = []
    for r in rows:
        media = r["media"]
        if media == "copper":
            ok, why = copper_ok(float(r["permanent_link_m"]), float(r["patch_m"]))
            if r.get("wiremap", "pass").lower() != "pass":
                ok, why = False, f"wiremap {r['wiremap']}"
            out.append(CableResult(r["cable_id"], media, "PASS" if ok else "FAIL", why))
        else:
            budget = fibre_loss_budget(
                float(r["permanent_link_m"]),
                r["fibre"],
                int(r["connector_pairs"]),
                int(r["splices"]),
            )
            measured = float(r["measured_loss_db"])
            ok = measured <= budget
            out.append(
                CableResult(
                    r["cable_id"],
                    media,
                    "PASS" if ok else "FAIL",
                    f"{measured:.2f} dB measured, budget {budget:.2f} dB",
                )
            )
    return out
