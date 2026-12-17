"""Supervising contractors: check every permit to work before the work starts.

Most hands-on maintenance on a site is done by specialist contractors. The
DCEO technician does not do their job for them, but does make sure they can
do it safely and without putting the customer load at risk. That means a
permit to work (PTW), an approved method statement (MOP), the risk
assessment (RAMS), a site induction, and an escort for critical plant.

The rule that matters most: **never work on path A and path B at the same
time.** The whole point of 2N is that one path always stays untouched.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from dcops.data import read_bundled

CRITICAL_PREFIXES = ("UPS", "GEN", "ATS", "SWG", "TX", "PDU", "BAT")


@dataclass(frozen=True)
class Permit:
    permit_id: str
    contractor: str
    task: str
    asset_id: str
    path: str
    start: datetime
    end: datetime
    mop_approved: bool
    rams_received: bool
    induction_done: bool
    escort: str

    @property
    def critical(self) -> bool:
        return self.asset_id.split("-")[0] in CRITICAL_PREFIXES

    def overlaps(self, other: Permit) -> bool:
        return self.start < other.end and other.start < self.end


@dataclass(frozen=True)
class PermitIssue:
    permit_id: str
    problem: str
    blocking: bool


def _yes(value: str) -> bool:
    return value.strip().lower() in {"yes", "y", "true", "1"}


def load_permits(path: str | Path | None = None) -> list[Permit]:
    if path is None:
        rows = read_bundled("permits.csv")
    else:
        with Path(path).open(newline="") as f:
            rows = list(csv.DictReader(f))
    return [
        Permit(
            permit_id=r["permit_id"],
            contractor=r["contractor"],
            task=r["task"],
            asset_id=r["asset_id"],
            path=r["path"].strip().upper(),
            start=datetime.fromisoformat(r["start"]),
            end=datetime.fromisoformat(r["end"]),
            mop_approved=_yes(r["mop_approved"]),
            rams_received=_yes(r["rams_received"]),
            induction_done=_yes(r["induction_done"]),
            escort=r["escort"].strip(),
        )
        for r in rows
    ]
