# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""The training matrix: who is allowed to do what, and until when.

A shift is only as safe as the people on it. Each competence (for example
LV switching or generator operation) has an expiry date, because people
need refresher training. The matrix answers three questions every week:

* Whose training runs out soon?
* Whose has already run out? (They must not do that task until renewed.)
* Does every shift still have at least one person for each critical task?
"""

# Rubaiya's note: A shift with nobody valid for LV switching is a gap, even if everybody is
# brilliant.

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from dcops.data import read_bundled

COMPETENCES: dict[str, str] = {
    "lv_switching": "LV switching (authorised person)",
    "generator_ops": "Generator operation",
    "ups_ops": "UPS operation",
    "hvac_ops": "HVAC and chiller operation",
    "bms_ops": "BMS operation",
    "first_aid": "First aid",
    "fire_warden": "Fire warden",
    "working_at_heights": "Working at heights",
}
# every shift needs at least one valid person for these
SHIFT_CRITICAL = ("lv_switching", "generator_ops", "ups_ops", "first_aid")
EXPIRING_DAYS = 30


@dataclass(frozen=True)
class Gap:
    """One gap in the training matrix: who, which skill, and why."""

    technician: str
    shift: str
    competence: str
    status: str  # MISSING, EXPIRED or EXPIRING
    expires: date | None

    @property
    def label(self) -> str:
        """A short text for the gap, for printing."""
        return COMPETENCES[self.competence]


def load_matrix(path: str | Path | None = None) -> list[dict]:
    """Read the training matrix from a CSV file (or the bundled example)."""
    if path is None:
        return read_bundled("training_matrix.csv")
    with Path(path).open(newline="") as f:
        return list(csv.DictReader(f))


def _expiry(value: str) -> date | None:
    """The date a training record runs out."""
    value = (value or "").strip()
    return date.fromisoformat(value) if value else None


def valid(row: dict, competence: str, today: date) -> bool:
    """True when the person may still do this task on this date."""
    expires = _expiry(row.get(competence, ""))
    return expires is not None and expires >= today


def gaps(matrix: list[dict], today: date, expiring_days: int = EXPIRING_DAYS) -> list[Gap]:
    """Expired and soon-to-expire training. MISSING only for shift-critical skills."""
    out: list[Gap] = []
    for row in matrix:
        for comp in COMPETENCES:
            expires = _expiry(row.get(comp, ""))
            if expires is None:
                if comp in SHIFT_CRITICAL:
                    out.append(Gap(row["technician"], row["shift"], comp, "MISSING", None))
                continue
            days = (expires - today).days
            if days < 0:
                out.append(Gap(row["technician"], row["shift"], comp, "EXPIRED", expires))
            elif days <= expiring_days:
                out.append(Gap(row["technician"], row["shift"], comp, "EXPIRING", expires))
    order = {"EXPIRED": 0, "EXPIRING": 1, "MISSING": 2}
    out.sort(key=lambda g: (order[g.status], g.expires or date.max, g.technician))
    return out


def shift_coverage(matrix: list[dict], today: date) -> dict[str, dict[str, int]]:
    """For each shift, how many people hold each shift-critical competence today."""
    cover: dict[str, dict[str, int]] = {}
    for row in matrix:
        shift = cover.setdefault(row["shift"], {c: 0 for c in SHIFT_CRITICAL})
        for comp in SHIFT_CRITICAL:
            shift[comp] += int(valid(row, comp, today))
    return cover


def uncovered(matrix: list[dict], today: date) -> list[tuple[str, str]]:
    """(shift, competence) pairs with nobody valid. These need action this week."""
    return [
        (shift, comp)
        for shift, counts in sorted(shift_coverage(matrix, today).items())
        for comp, n in counts.items()
        if n == 0
    ]
