# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Supervising contractors: check every permit to work before the work starts.

Most hands-on maintenance on a site is done by specialist contractors. The
DCEO technician does not do their job for them, but does make sure they can
do it safely and without putting the customer load at risk. That means a
permit to work (PTW), an approved method statement (MOP), the risk
assessment (RAMS), a site induction, and an escort for critical plant.

The rule that matters most: **never work on path A and path B at the same
time.** The whole point of 2N is that one path always stays untouched.
"""

# Rubaiya's note: Never A and B at the same time. If I remember one rule from this repo, it is
# this one.

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from dcops.data import read_bundled

CRITICAL_PREFIXES = ("UPS", "GEN", "ATS", "SWG", "TX", "PDU", "BAT")


@dataclass(frozen=True)
class Permit:
    """One permit to work for a contractor, as read from the CSV file."""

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
        """True when the work touches critical plant, so it needs extra care."""
        return self.asset_id.split("-")[0] in CRITICAL_PREFIXES

    def overlaps(self, other: Permit) -> bool:
        """True when two permits are open at the same time."""
        return self.start < other.end and other.start < self.end


@dataclass(frozen=True)
class PermitIssue:
    """One problem found on a permit, and whether it blocks the work."""

    permit_id: str
    problem: str
    blocking: bool


def _yes(value: str) -> bool:
    """Read yes or no from the CSV file as True or False."""
    return value.strip().lower() in {"yes", "y", "true", "1"}


def load_permits(path: str | Path | None = None) -> list[Permit]:
    """Read the permits from a CSV file (or the bundled example)."""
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


def check_permits(permits: list[Permit]) -> list[PermitIssue]:
    """Everything that should stop (or at least slow down) a permit."""
    issues: list[PermitIssue] = []
    for p in permits:
        if p.end <= p.start:
            issues.append(PermitIssue(p.permit_id, "Ends before it starts", True))
        if not p.mop_approved:
            issues.append(PermitIssue(p.permit_id, "Method statement (MOP) not approved", True))
        if not p.rams_received:
            issues.append(PermitIssue(p.permit_id, "Risk assessment (RAMS) not received", True))
        if not p.induction_done:
            issues.append(PermitIssue(p.permit_id, "Contractor has no site induction", True))
        if p.critical and not p.escort:
            issues.append(PermitIssue(p.permit_id, "Critical plant without a site escort", True))
        elif not p.escort:
            issues.append(
                PermitIssue(p.permit_id, "No escort named (fine for low-risk work)", False)
            )
    for i, a in enumerate(permits):
        for b in permits[i + 1 :]:
            if a.path and b.path and a.path != b.path and a.overlaps(b):
                issues.append(
                    PermitIssue(
                        a.permit_id,
                        f"Overlaps {b.permit_id} on the other power path: never A and B at once",
                        True,
                    )
                )
    return issues


def ready_to_start(permits: list[Permit], issues: list[PermitIssue]) -> list[str]:
    """Permit ids with no blocking issue."""
    blocked = {i.permit_id for i in issues if i.blocking}
    return [p.permit_id for p in permits if p.permit_id not in blocked]
