"""Preventive maintenance (PM): fix things before they break.

Reads an asset register (what we own, which PM task it needs, how often, when
it was last done) and works out what is overdue, what is due soon, and the PM
compliance percentage that a facilities manager reports every month.
"""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from pathlib import Path

from dcops.data import read_bundled

DUE_SOON_DAYS = 14
STATUS_ORDER = {"OVERDUE": 0, "DUE_SOON": 1, "OK": 2}
CRITICALITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}


@dataclass(frozen=True)
class PmTask:
    asset_id: str
    type: str
    location: str
    pm_task: str
    interval_days: int
    last_done: date
    criticality: str

    def due_date(self) -> date:
        return self.last_done + timedelta(days=self.interval_days)
