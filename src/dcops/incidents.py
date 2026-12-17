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
