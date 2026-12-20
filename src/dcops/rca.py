# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Root cause analysis, led like a meeting and not like a blame game.

For each fault there are five whys, a fishbone (Ishikawa) diagram, the subject
matter experts (SMEs) who should be in the room, and mitigation actions with
an owner. The output is a Markdown pack the lead technician brings to the
RCA meeting, so the hour is spent on decisions and not on finding the data.
"""

# Rubaiya's note: Five whys sounds easy until the third why. Then it gets honest.

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from dcops import faults
from dcops.incidents import Incident


@dataclass(frozen=True)
class RcaKit:
    """Everything an RCA meeting needs for one fault: whys, fishbone, experts, actions."""

    five_whys: tuple[str, ...]
    fishbone: dict[str, tuple[str, ...]]  # category -> causes
    smes: tuple[str, ...]
    mitigations: tuple[tuple[str, str], ...]  # (action, owner)


KITS: dict[str, RcaKit] = {
    "CRAH_TRIP": RcaKit(
        five_whys=(
            "Why did the inlet go above 27 C? Because CRAH-2 stopped and the airflow near its racks dropped.",
            "Why did CRAH-2 stop? Its fan tripped on overload.",
            "Why did the fan overload? A clogged filter and a worn belt made the motor work harder.",
            "Why were the filter and belt in that state? The quarterly PM was 32 days overdue.",
            "Why was the PM overdue? The PM schedule had no escalation when a task slipped.",
        ),
        fishbone={
            "Equipment": ("Worn belt", "Clogged filter"),
            "Method": ("No escalation for overdue PM",),
            "Environment": ("Weak containment near CRAH-2",),
            "Measurement": ("Alarm on temperature only, not on lost redundancy",),
        },
        smes=("Mechanical / HVAC SME", "CRAH vendor service engineer", "Maintenance planner"),
        mitigations=(
            ("Complete the overdue CRAH-2 PM and inspect the other belts", "Mechanical technician"),
            ("Add automatic escalation for PM overdue by more than 7 days", "Maintenance planner"),
            ("Survey containment and blanking panels near CRAH-2", "Shift lead"),
        ),
    ),
    "UTILITY_LOSS": RcaKit(
        five_whys=(
            "Why did path A move to the generator? The grid supply to path A was lost.",
            "Why was the grid supply lost? Unknown yet: waiting for the grid operator report.",
            "Why did the IT load not notice? UPS-A bridged the gap and GEN-A started in time.",
            "Why did GEN-A start in time? Monthly test runs and starter battery checks are on time.",
            "Why does that matter? Because the next event may be longer, so the process must stay this way.",
        ),
        fishbone={
            "Equipment": ("Upstream grid fault",),
            "Method": ("Retransfer delay of 5 min",),
            "Environment": ("Storm or construction near the grid feed",),
            "Measurement": ("No live grid power quality monitoring",),
        },
        smes=("Electrical SME", "Grid operator contact", "Generator vendor"),
        mitigations=(
            ("Get the grid operator fault report and add it to the incident", "Shift lead"),
            ("Refuel GEN-A and log the fuel used", "Electrical technician"),
            ("Review the case for a power quality meter on the incomer", "Electrical SME"),
        ),
    ),
    "GEN_FAIL_TO_START": RcaKit(
        five_whys=(
            "Why did UPS-A drop its output? Its battery ran flat after about 11 minutes.",
            "Why did the battery run flat? GEN-A never started, so nothing replaced the grid.",
            "Why did GEN-A not start? To be confirmed: starter battery, fuel or control mode.",
            "Why was this not caught earlier? The annual load bank test was overdue.",
            "Why was the test overdue? The test needs a planned shutdown window that kept moving.",
        ),
        fishbone={
            "Equipment": ("Starter battery", "Fuel system"),
            "Method": ("Overdue load bank test", "No second check of AUTO mode"),
            "People": ("Unclear owner for rescheduling tests",),
            "Measurement": ("No alarm when the generator is not in AUTO",),
        },
        smes=("Electrical SME", "Generator vendor", "Operations manager"),
        mitigations=(
            ("Run and record the overdue load bank test", "Electrical technician"),
            ("Add a 'generator not in AUTO' alarm to the BMS", "Controls / BMS SME"),
            ("Give rescheduled tests a named owner and a hard deadline", "Operations manager"),
        ),
    ),
    "SENSOR_DRIFT": RcaKit(
        five_whys=(
            "Why did the supply air reading go up? The sensor drifted, the room did not change.",
            "Why did the sensor drift? It is past its calibration interval.",
            "Why was calibration missed? The BMS calibration PM was 30 days overdue.",
            "Why did nobody notice the drift? Only one sensor watches that spot.",
            "Why only one? The original design did not ask for cross-checks.",
        ),
        fishbone={
            "Equipment": ("Ageing sensor",),
            "Method": ("Overdue calibration PM",),
            "Measurement": ("No second sensor to cross-check",),
        },
        smes=("Controls / BMS SME", "BMS vendor"),
        mitigations=(
            ("Recalibrate or replace the sensor", "Controls / BMS SME"),
            ("Keep the sensor disagreement alarm and add it to other zones", "Controls / BMS SME"),
        ),
    ),
}


def kit_for(code: str) -> RcaKit:
    """Find the RCA kit for a fault code."""
    return KITS[faults.get(code).code]


def fishbone_mermaid(head: str, kit: RcaKit) -> str:
    """Draw the fishbone (cause and effect) diagram as Mermaid text."""
    lines = ["```mermaid", "flowchart LR", f'    HEAD(["{head}"])']
    for i, (category, causes) in enumerate(kit.fishbone.items()):
        lines.append(f'    B{i}["{category}"]:::bone --> HEAD')
        for j, cause in enumerate(causes):
            lines.append(f'    C{i}{j}["{cause}"]:::cause --> B{i}')
    lines += [
        "    classDef bone fill:#0F2A33,color:#FFFFFF,stroke:#00A6A6,stroke-width:2px",
        "    classDef cause fill:#FFF6DD,color:#0F2A33,stroke:#FFB000",
        "    style HEAD fill:#E4572E,color:#FFFFFF,stroke:#7A2614,stroke-width:3px",
        "```",
    ]
    return "\n".join(lines)


def to_markdown(incident: Incident) -> str:
    """Write the RCA meeting pack as Markdown."""
    kit = kit_for(incident.fault.code)
    f = incident.fault
    lines = [
        f"# RCA pack: {incident.incident_id} {f.title}",
        "",
        "> [!IMPORTANT]",
        "> Blameless. We look for weak processes and weak barriers, not for a person to blame.",
        "",
        "## Who is in the room",
        "",
        "- RCA lead (runs the meeting, owns this document)",
    ]
    lines += [f"- {s}" for s in kit.smes]
    lines += [
        "",
        "## Agenda (45 minutes)",
        "",
        "1. Timeline and facts, read out loud (10 min)",
        "2. Five whys, challenged by the SMEs (15 min)",
        "3. Fishbone: anything we missed? (10 min)",
        "4. Agree mitigations, owners and dates (10 min)",
        "",
        "## Facts",
        "",
    ]
    lines += [f"- {x}" for x in incident.facts]
    lines += [
        "",
        "## Five whys",
        "",
        "> [!NOTE]",
        "> A working hypothesis until every item on the missing evidence list is closed.",
        "",
    ]
    lines += [f"{i}. {w}" for i, w in enumerate(kit.five_whys, 1)]
    lines += ["", "## Fishbone", "", fishbone_mermaid(f.asset + " " + f.code, kit), ""]
    lines += ["## Mitigations", "", "| Action | Owner | Due | Done |", "|---|---|---|---|"]
    lines += [f"| {a} | {o} | | ☐ |" for a, o in kit.mitigations]
    lines.append("")
    return "\n".join(lines)


def write_all(incidents: list[Incident], out_dir: str | Path) -> list[Path]:
    """Write one RCA pack for every fault of the day into a folder."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for inc in incidents:
        path = out / f"RCA-{inc.incident_id}.md"
        path.write_text(to_markdown(inc), encoding="utf-8")
        paths.append(path)
    return paths
