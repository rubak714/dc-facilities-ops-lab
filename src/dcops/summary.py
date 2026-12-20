# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""The trend summary: one page for the facilities manager.

It pulls everything together (telemetry, alarms, PM status and the walkthrough
round) into a few numbers and a numbered list of recommended actions. A
manager should be able to read it in two minutes and know what to approve.
"""

# Rubaiya's note: The page a manager reads. Short on purpose, because managers also have shifts.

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
    """The numbers for the trend summary of one day."""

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
        """Turn this into a plain dictionary, ready for JSON."""
        return asdict(self)


def metrics(
    scenario: Scenario,
    events: list[AlarmEvent],
    pm_statuses: list[PmStatus],
    pm_compliance: float,
    findings: list[Finding],
) -> Metrics:
    """Work out the summary numbers from the readings, alarms and maintenance."""
    rows = scenario.rows
    n = len(rows)
    site = scenario.site
    it_down = sum(
        1 for r in rows if r["ups_a_load_kw"] + r["ups_b_load_kw"] < r["it_load_kw"] - 0.01
    )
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


def recommended_actions(
    m: Metrics,
    events: list[AlarmEvent],
    pm_statuses: list[PmStatus],
    findings: list[Finding],
) -> list[str]:
    """Most important first. Every action says what to do, not only what is wrong."""
    names = {e.alarm for e in alarm_engine.raised(events)}
    actions: list[str] = []
    if m.ups_a_output_lost_min:
        actions.append(
            f"UPS-A dropped its output for {m.ups_a_output_lost_min} min and path B carried the "
            "site alone. Find out why GEN-A did not start before the next grid event."
        )
    if m.redundancy_lost_min:
        actions.append(
            f"Cooling ran at N for {m.redundancy_lost_min} min and the inlet was above 27 C for "
            f"{m.inlet_high_min} min with 3 of 4 units running. Check airflow and containment: "
            "3 units are enough on paper but were not enough in the aisle."
        )
    if m.on_generator_min:
        actions.append(
            f"Path A ran on the generator for {m.on_generator_min} min. Get the grid fault "
            "report, check the battery recharge, and top up the fuel "
            f"({m.fuel_used_pct:.1f} % used)."
        )
    if "SENSOR_DISAGREEMENT" in names:
        actions.append(
            "The supply air sensor drifted. Check it with a calibrated handheld and schedule a "
            "recalibration (the BMS-1 calibration PM is linked)."
        )
    for s in pm_statuses:
        if s.status == "OVERDUE":
            actions.append(
                f"PM overdue: {s.task.asset_id} {s.task.pm_task} ({s.days_overdue} days). "
                "Plan it with a MOP this week."
            )
    for f in findings:
        actions.append(
            f"Round finding: {f.asset_id} {f.reading} = {f.value} (limit {f.limit}). "
            f"{f.why.rstrip('.')}."
        )
    return actions


def to_markdown(
    scenario: Scenario,
    m: Metrics,
    actions: list[str],
    events: list[AlarmEvent],
) -> str:
    """Write the one page trend summary as Markdown."""
    sev = m.alarms_by_severity
    lines = [
        "# Facilities trend summary",
        "",
        f"**Period:** {scenario.start:%Y-%m-%d} (24 h simulated, scenario `{scenario.name}`, "
        f"seed {scenario.seed})  ",
        f"**Site:** {scenario.site.name}, training data only",
        "",
        "## Key numbers",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| IT power availability | {m.it_availability_pct:.3f} % |",
        f"| Average / peak IT load | {m.avg_it_kw:.1f} kW / {m.peak_it_kw:.1f} kW |",
        "| Alarms raised (critical / major / minor) | "
        f"{sev['CRITICAL']} / {sev['MAJOR']} / {sev['MINOR']} |",
        f"| Minutes with cooling redundancy lost | {m.redundancy_lost_min} |",
        f"| Minutes with inlet above 27 C | {m.inlet_high_min} |",
        f"| Minutes UPS-A on battery | {m.on_battery_min} |",
        f"| Minutes path A on generator | {m.on_generator_min} |",
        f"| Minutes UPS-A output lost | {m.ups_a_output_lost_min} |",
        f"| PM compliance (tasks not overdue) | {m.pm_compliance_pct} % |",
        f"| PM overdue / due in 14 days | {m.pm_overdue} / {m.pm_due_soon} |",
        f"| Walkthrough findings | {m.round_findings} |",
        "",
        "## Recommended actions",
        "",
    ]
    lines += [f"{i}. {a}" for i, a in enumerate(actions, 1)] or ["Nothing to do. Enjoy the coffee."]
    lines += ["", "## Alarm log", "", "| Time | Event | Alarm | Severity |", "|---|---|---|---|"]
    lines += [f"| {e.clock} | {e.event} | `{e.alarm}` | {e.severity} |" for e in events]
    if not events:
        lines.append("| | | *no alarms all day* | |")
    return "\n".join(lines) + "\n"
