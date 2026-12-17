"""Facility tickets and SLA clocks.

When an alarm raises, a ticket opens and two clocks start: one to respond
(someone is on it) and one to resolve (redundancy is back). The targets
below are example values for the simulation, not any company's real SLAs.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from dcops.alarms import AlarmEvent

AT_RISK_FRACTION = 0.25  # less than a quarter of the time left means "at risk"


@dataclass(frozen=True)
class Priority:
    name: str
    meaning: str
    respond: timedelta
    resolve: timedelta
