"""The training matrix: who is allowed to do what, and until when.

A shift is only as safe as the people on it. Each competence (for example
LV switching or generator operation) has an expiry date, because people
need refresher training. The matrix answers three questions every week:

* Whose training runs out soon?
* Whose has already run out? (They must not do that task until renewed.)
* Does every shift still have at least one person for each critical task?
"""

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
    technician: str
    shift: str
    competence: str
    status: str  # MISSING, EXPIRED or EXPIRING
    expires: date | None

    @property
    def label(self) -> str:
        return COMPETENCES[self.competence]


def load_matrix(path: str | Path | None = None) -> list[dict]:
    if path is None:
        return read_bundled("training_matrix.csv")
    with Path(path).open(newline="") as f:
        return list(csv.DictReader(f))


def _expiry(value: str) -> date | None:
    value = (value or "").strip()
    return date.fromisoformat(value) if value else None


def valid(row: dict, competence: str, today: date) -> bool:
    expires = _expiry(row.get(competence, ""))
    return expires is not None and expires >= today
