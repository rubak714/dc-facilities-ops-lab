# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Preventive maintenance (PM): fix things before they break.

Reads an asset register (what we own, which PM task it needs, how often, when
it was last done) and works out what is overdue, what is due soon, and the PM
compliance percentage that a facilities manager reports every month.
"""

# Rubaiya's note: 81 % PM compliance. My plants at home would score lower.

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
    """One maintenance task from the register: what, which asset, how often."""

    asset_id: str
    type: str
    location: str
    pm_task: str
    interval_days: int
    last_done: date
    criticality: str

    def due_date(self) -> date:
        """The date the task is due next."""
        return self.last_done + timedelta(days=self.interval_days)


@dataclass(frozen=True)
class PmStatus:
    """Where one task stands today: OK, due soon or overdue."""

    task: PmTask
    due_date: date
    days_left: int
    status: str

    @property
    def days_overdue(self) -> int:
        """How many days late the task is (0 when it is not late)."""
        return max(0, -self.days_left)

    def to_dict(self) -> dict:
        """Turn this into a plain dictionary, ready for JSON."""
        d = asdict(self.task)
        d.update(
            last_done=self.task.last_done.isoformat(),
            due_date=self.due_date.isoformat(),
            days_left=self.days_left,
            status=self.status,
        )
        return d


def _task(row: dict) -> PmTask:
    """Read one row of the register as a PmTask."""
    return PmTask(
        asset_id=row["asset_id"],
        type=row["type"],
        location=row["location"],
        pm_task=row["pm_task"],
        interval_days=int(row["interval_days"]),
        last_done=date.fromisoformat(row["last_done"]),
        criticality=row["criticality"],
    )


def load_register(path: str | Path | None = None) -> list[PmTask]:
    """Load an asset register CSV. Without a path, the bundled example is used."""
    if path is None:
        rows = read_bundled("assets.csv")
    else:
        with Path(path).open(newline="") as f:
            rows = list(csv.DictReader(f))
    return [_task(r) for r in rows]


def pm_status(
    tasks: list[PmTask], today: date, due_soon_days: int = DUE_SOON_DAYS
) -> list[PmStatus]:
    """Status of every task, worst first: overdue, then due soon, then OK."""
    result = []
    for t in tasks:
        due = t.due_date()
        days_left = (due - today).days
        if days_left < 0:
            status = "OVERDUE"
        elif days_left <= due_soon_days:
            status = "DUE_SOON"
        else:
            status = "OK"
        result.append(PmStatus(t, due, days_left, status))
    result.sort(
        key=lambda s: (
            STATUS_ORDER[s.status],
            CRITICALITY_ORDER.get(s.task.criticality, 9),
            s.days_left,
        )
    )
    return result


def compliance_pct(statuses: list[PmStatus]) -> float:
    """Share of PM tasks that are not overdue."""
    if not statuses:
        return 100.0
    ok = sum(1 for s in statuses if s.status != "OVERDUE")
    return round(100 * ok / len(statuses), 1)


def overdue_for(statuses: list[PmStatus], asset_id: str) -> list[PmStatus]:
    """Overdue tasks for one asset. Handy when that asset just failed."""
    return [s for s in statuses if s.task.asset_id == asset_id and s.status == "OVERDUE"]


def write_schedule(statuses: list[PmStatus], path: str | Path) -> Path:
    """Save the maintenance status as a CSV file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "status",
        "asset_id",
        "type",
        "pm_task",
        "criticality",
        "last_done",
        "due_date",
        "days_left",
    ]
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(s.to_dict() for s in statuses)
    return path
