# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Incident reports in plain Markdown, written straight from the data.

Every report keeps three things apart, because mixing them up is how wrong
conclusions happen at 3am:

* **Facts**: what the telemetry and the alarm log really show.
* **Possible causes**: ideas, not conclusions. Each one needs evidence.
* **Missing evidence**: what we still have to go and look at.
"""

# Rubaiya's note: Facts, then causes, then what we still do not know. I like that order for life,
# too.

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
    """One incident: what broke, when, and the alarms that showed it."""

    incident_id: str
    fault: faults.Fault
    injected: InjectedFault
    events: list[AlarmEvent]
    facts: list[str]
    overdue_pm: list[PmStatus]

    @property
    def first_alarm(self) -> AlarmEvent | None:
        """The first alarm that showed this incident."""
        return next((e for e in self.events if e.event == "RAISE"), None)


def _minute(ts: str) -> int:
    """Turn a timestamp into the minute of the day."""
    t = datetime.fromisoformat(ts)
    return t.hour * 60 + t.minute


def _clock(minute: int) -> str:
    """Turn a minute of the day into HH.MM."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def _plural(n: int, word: str) -> str:
    """Say "1 minute" but "2 minutes"."""
    return word if n == 1 else word + "s"


def _facts(code: str, rows: list[dict], events: list[AlarmEvent], site) -> list[str]:
    """Collect the facts for the report straight from the readings."""
    window = [r for r in rows if r["_in_window"]]
    facts: list[str] = []
    if code == "CRAH_TRIP":
        low = min(r["crah_running"] for r in window)
        peak = max(window, key=lambda r: r["inlet_temp_c"])
        hot = sum(1 for r in window if r["inlet_temp_c"] > alarm_engine.INLET_HIGH_C)
        facts += [
            f"Running cooling units dropped from {site.crah_installed} to {low}.",
            f"Inlet temperature peaked at {peak['inlet_temp_c']:.1f} C "
            f"at {peak['timestamp'][11:16]}.",
            f"Inlet was above {alarm_engine.INLET_HIGH_C:g} C for {hot} minutes.",
            f"Remaining fans reached {max(r['crah_fan_pct'] for r in window):.0f} % speed.",
        ]
        first = {e.alarm: _minute(e.timestamp) for e in reversed(events) if e.event == "RAISE"}
        if {"COOLING_REDUNDANCY_LOST", "INLET_TEMP_HIGH"} <= first.keys():
            lead = first["INLET_TEMP_HIGH"] - first["COOLING_REDUNDANCY_LOST"]
            facts.append(f"The redundancy alarm came {lead} minutes before the temperature alarm.")
    elif code in ("UTILITY_LOSS", "GEN_FAIL_TO_START"):
        lost = sum(1 for r in window if r["utility_a_ok"] == 0)
        battery = sum(r["ups_a_on_battery"] for r in window)
        on_gen = sum(r["ats_a_on_gen"] for r in window)
        low_batt = min(r["ups_a_battery_pct"] for r in window)
        facts += [
            f"Grid supply on path A was lost for {lost} minutes.",
            f"UPS-A ran on battery for {battery} {_plural(battery, 'minute')}, "
            f"lowest charge {low_batt:.0f} %.",
        ]
        if on_gen:
            fuel = window[0]["gen_a_fuel_pct"] - window[-1]["gen_a_fuel_pct"]
            facts.append(f"Path A ran on GEN-A for {on_gen} minutes and used {fuel:.1f} % fuel.")
        else:
            facts.append("GEN-A never started.")
        out = [r for r in window if r["ups_a_output_ok"] == 0]
        if out:
            peak_b = max(r["ups_b_load_kw"] for r in out)
            facts.append(
                f"UPS-A dropped its output for {len(out)} minutes; UPS-B carried up to "
                f"{peak_b:.1f} kW alone ({100 * peak_b / site.ups_kw:.0f} % of its rating)."
            )
        dropped = any(
            r["ups_a_load_kw"] + r["ups_b_load_kw"] < r["it_load_kw"] - 0.01 for r in window
        )
        facts.append(
            "The IT load lost power." if dropped else "The IT load stayed powered the whole time."
        )
    elif code == "SENSOR_DRIFT":
        gap = [
            abs((r["inlet_temp_c"] - site.supply_air_offset_c) - r["supply_air_sensor_c"])
            for r in window
        ]
        facts += [
            f"The supply air sensor drifted up to {max(gap):.1f} C away from what the "
            "inlet readings predict.",
            f"Inlet temperature stayed between {min(r['inlet_temp_c'] for r in window):.1f} and "
            f"{max(r['inlet_temp_c'] for r in window):.1f} C, so the room itself was fine.",
        ]
    return facts


def build_incidents(
    scenario: Scenario, events: list[AlarmEvent], pm_statuses: list[PmStatus] | None = None
) -> list[Incident]:
    """One incident per injected fault, with the alarms that belong to it."""
    day = scenario.start.strftime("%Y%m%d")
    incidents = []
    for n, injected in enumerate(sorted(scenario.truth, key=lambda f: f.start_minute), 1):
        fault = faults.get(injected.code)
        lo = injected.start_minute
        hi = injected.end_minute + AFTERMATH_MINUTES
        expected = alarm_engine.EXPECTED_ALARMS.get(injected.code, set())
        mine = [e for e in events if e.alarm in expected and lo <= _minute(e.timestamp) <= hi]
        rows = [dict(r, _in_window=lo <= i <= hi) for i, r in enumerate(scenario.rows)]
        overdue = overdue_for(pm_statuses or [], fault.pm_link) if fault.pm_link else []
        incidents.append(
            Incident(
                incident_id=f"INC-{day}-{n:02d}",
                fault=fault,
                injected=injected,
                events=mine,
                facts=_facts(injected.code, rows, mine, scenario.site),
                overdue_pm=overdue,
            )
        )
    return incidents


def to_markdown(incident: Incident, scenario: Scenario) -> str:
    """Write one incident report as Markdown."""
    f = incident.fault
    lines = [
        f"# {incident.incident_id} {f.title} (simulated)",
        "",
        "> [!NOTE]",
        f"> Written by `dcops incident` from scenario `{scenario.name}` (seed {scenario.seed}). "
        "Training data only, no real site.",
        "",
        "| | |",
        "|---|---|",
        f"| **Asset** | {f.asset} |",
        f"| **Severity** | {f.severity} |",
        f"| **Window** | {scenario.start:%Y-%m-%d}, {incident.injected.window} |",
        f"| **Procedure** | [{f.procedure}](../procedures/{f.procedure}) |",
        "",
        "## What happened",
        "",
        f.story,
        "",
        "## Timeline",
        "",
        "| Time | Event | Alarm | Severity |",
        "|---|---|---|---|",
    ]
    lines += [f"| {e.clock} | {e.event} | `{e.alarm}` | {e.severity} |" for e in incident.events]
    if incident.events:
        lines += ["", "```mermaid", "timeline", f"    title {f.asset}, {f.title}"]
        grouped: dict[str, list[str]] = {}
        for e in incident.events:
            verb = "raised" if e.event == "RAISE" else "cleared"
            # Mermaid splits on ":", so the time is written 14.00 here
            grouped.setdefault(e.clock.replace(":", "."), []).append(f"{e.alarm} {verb}")
        for clock, items in grouped.items():
            lines.append(f"    {clock} : " + " : ".join(items))
        lines.append("```")
    lines += ["", "## Facts (from the data)", ""]
    lines += [f"- {x}" for x in incident.facts]
    for s in incident.overdue_pm:
        lines.append(
            f"- PM register: {s.task.asset_id} '{s.task.pm_task}' was {s.days_overdue} days "
            "overdue on this day."
        )
    lines += ["", "## Possible causes (not confirmed)", ""]
    lines += [f"- {x}" for x in f.possible_causes]
    lines += ["", "## Missing evidence", ""]
    lines += [f"- [ ] {x}" for x in f.missing_evidence]
    lines += ["", "## Immediate actions", ""]
    lines += [f"{i}. {x}" for i, x in enumerate(f.immediate_actions, 1)]
    lines += ["", "## Prevention", ""]
    lines += [f"- {x}" for x in f.prevention]
    lines += [
        "",
        "## Safety",
        "",
        f"Any hands-on work for this incident starts with `dcops safety {f.safety_task}`. "
        "Nobody opens a panel because an alarm is red.",
        "",
    ]
    return "\n".join(lines)


def write_all(incidents: list[Incident], scenario: Scenario, out_dir: str | Path) -> list[Path]:
    """Write every incident report of the day into a folder."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for inc in incidents:
        slug = inc.fault.code.lower().replace("_", "-")
        path = out / f"{inc.incident_id}-{slug}.md"
        path.write_text(to_markdown(inc, scenario), encoding="utf-8")
        paths.append(path)
    return paths
