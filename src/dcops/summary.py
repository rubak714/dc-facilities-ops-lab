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


def metrics(
    scenario: Scenario,
    events: list[AlarmEvent],
    pm_statuses: list[PmStatus],
    pm_compliance: float,
    findings: list[Finding],
) -> Metrics:
    rows = scenario.rows
    n = len(rows)
    site = scenario.site
    it_down = sum(1 for r in rows if r["ups_a_load_kw"] + r["ups_b_load_kw"] < r["it_load_kw"] - 0.01)
    by_sev = Counter(e.severity for e in alarm_engine.raised(events))
    return Metrics(
        minutes=n,
        it_availability_pct=round(100 * (n - it_down) / n, 3),
        avg_it_kw=round(sum(r["it_load_kw"] for r in rows) / n, 1),
        peak_it_kw=round(max(r["it_load_kw"] for r in rows), 1),
        alarms_by_severity={s: by_sev.get(s, 0) for s in ("CRITICAL", "MAJOR", "MINOR")},
        redundancy_lost_min=sum(1 for r in rows if r["crah_running"] <= site.crah_needed),
        inlet_high_min=sum(1 for r in rows if r["inlet_temp_c"] > alarm_engine.INLET_HIGH_C),
        on_battery_min=sum(r["ups_a_on_battery"] for r in rows),
        on_generator_min=sum(r["ats_a_on_gen"] for r in rows),
        ups_a_output_lost_min=sum(1 for r in rows if r["ups_a_output_ok"] == 0),
        fuel_used_pct=round(rows[0]["gen_a_fuel_pct"] - rows[-1]["gen_a_fuel_pct"], 2),
        pm_compliance_pct=pm_compliance,
        pm_overdue=sum(1 for s in pm_statuses if s.status == "OVERDUE"),
        pm_due_soon=sum(1 for s in pm_statuses if s.status == "DUE_SOON"),
        round_findings=len(findings),
    )
