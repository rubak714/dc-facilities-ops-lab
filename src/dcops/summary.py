"""The trend summary: one page for the facilities manager.

It pulls everything together (telemetry, alarms, PM status and the walkthrough
round) into a few numbers and a numbered list of recommended actions. A
manager should be able to read it in two minutes and know what to approve.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass

from dcops import alarms as alarm_engine
from dcops.alarms import AlarmEvent
from dcops.pm import PmStatus
from dcops.rounds import Finding
from dcops.simulate import Scenario
