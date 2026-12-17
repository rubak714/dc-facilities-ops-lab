"""Incident reports in plain Markdown, written straight from the data.

Every report keeps three things apart, because mixing them up is how wrong
conclusions happen at 3am:

* **Facts**: what the telemetry and the alarm log really show.
* **Possible causes**: ideas, not conclusions. Each one needs evidence.
* **Missing evidence**: what we still have to go and look at.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from dcops import alarms as alarm_engine
from dcops import faults
from dcops.alarms import AlarmEvent
from dcops.pm import PmStatus, overdue_for
from dcops.simulate import InjectedFault, Scenario

AFTERMATH_MINUTES = 90  # alarms up to 90 min after a fault ends still belong to it


@dataclass(frozen=True)
class Incident:
    incident_id: str
    fault: faults.Fault
    injected: InjectedFault
    events: list[AlarmEvent]
    facts: list[str]
    overdue_pm: list[PmStatus]

    @property
    def first_alarm(self) -> AlarmEvent | None:
        return next((e for e in self.events if e.event == "RAISE"), None)


def _minute(ts: str) -> int:
    t = datetime.fromisoformat(ts)
    return t.hour * 60 + t.minute


def _clock(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"
