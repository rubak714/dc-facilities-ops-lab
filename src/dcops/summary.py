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


@dataclass(frozen=True)
class Metrics:
    minutes: int
    it_availability_pct: float
    avg_it_kw: float
    peak_it_kw: float
    alarms_by_severity: dict[str, int]
    redundancy_lost_min: int
    inlet_high_min: int
    on_battery_min: int
    on_generator_min: int
    ups_a_output_lost_min: int
    fuel_used_pct: float
    pm_compliance_pct: float
    pm_overdue: int
    pm_due_soon: int
    round_findings: int

    def to_dict(self) -> dict:
        return asdict(self)
