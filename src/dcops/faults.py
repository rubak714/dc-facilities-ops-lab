# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""What each simulated fault means for the people on shift.

The simulator uses the codes to break things. The incident writer and the
``dcops explain`` command use the rest: what you will see, what it could be,
what evidence is still missing, what to do now and how to stop it happening
again. A guard-rail test makes sure no fault is missing a part.
"""

# Rubaiya's note: Not just what a fault is, but what it means for the shift. That was the lesson
# for me.

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Fault:
    """Everything the lab knows about one fault: causes, evidence, actions, prevention."""

    code: str
    title: str
    asset: str
    severity: str
    story: str
    symptoms: tuple[str, ...]
    possible_causes: tuple[str, ...]
    missing_evidence: tuple[str, ...]
    immediate_actions: tuple[str, ...]
    prevention: tuple[str, ...]
    procedure: str
    safety_task: str
    pm_link: str = ""


CATALOG: dict[str, Fault] = {
    f.code: f
    for f in (
        Fault(
            code="CRAH_TRIP",
            title="Cooling unit trip and high inlet temperature",
            asset="CRAH-2",
            severity="MAJOR",
            story=(
                "One of four cooling units stops. On paper three units are enough, so the hall "
                "is now at N with no spare. In practice the racks near the failed unit get warm, "
                "and the inlet temperature climbs past 27 C about an hour later."
            ),
            symptoms=(
                "Running cooling units drop from 4 to 3",
                "Fan speed on the remaining units goes up",
                "Inlet temperature rises slowly, then crosses 27 C",
            ),
            possible_causes=(
                "Worn belt or blocked filter (check the PM register first)",
                "Fan motor or controller fault",
                "Loss of power to the unit",
                "Chilled water supply problem (valve, pump, chiller)",
            ),
            missing_evidence=(
                "Unit fault code and controller log",
                "Power status of the unit at its local isolator",
                "Chilled water supply and return temperatures",
                "Whether 3 units really carry the heat: capacity on paper is not airflow in the aisle",
            ),
            immediate_actions=(
                "Tell the shift lead as soon as redundancy is lost, not when it gets hot",
                "Check the unit locally: alarms, isolator, filters, belt",
                "Watch inlet temperatures near the failed unit closely",
                "Call the vendor with the fault code if it does not restart cleanly",
            ),
            prevention=(
                "Close the overdue CRAH-2 PM and review why it slipped",
                "Alarm on lost redundancy, not only on temperature",
                "Check containment and blanking panels near CRAH-2",
            ),
            procedure="EOP-002-cooling-unit-failure.md",
            safety_task="crah-filter-change",
            pm_link="CRAH-2",
        ),
        Fault(
            code="UTILITY_LOSS",
            title="Utility power loss on path A, generator takes the load",
            asset="UTILITY-A",
            severity="CRITICAL",
            story=(
                "The grid supply to path A drops. UPS-A carries the load on battery for a moment, "
                "generator GEN-A starts, and the ATS moves path A onto the generator. Twenty "
                "minutes later the grid is back, the ATS waits five minutes for a stable supply, "
                "then transfers back. The IT load never notices. This is the design working."
            ),
            symptoms=(
                "Utility supply on path A reads zero",
                "UPS-A on battery for a short time",
                "GEN-A running and the ATS on the generator side",
            ),
            possible_causes=(
                "Fault on the grid operator side",
                "Upstream breaker or transformer trip on site",
                "Protection relay operation",
            ),
            missing_evidence=(
                "Grid operator fault report",
                "Protection relay and breaker logs",
                "Generator start time and ATS transfer time from the controllers",
            ),
            immediate_actions=(
                "Confirm the generator started and the ATS transferred",
                "Confirm path B is healthy",
                "Watch fuel level, generator alarms and battery recharge",
                "Follow EOP-001 and keep a timeline",
            ),
            prevention=(
                "Keep the monthly generator run and annual load bank test on time",
                "Top up fuel after every run",
                "Review the retransfer delay with the electrical team",
            ),
            procedure="EOP-001-utility-power-loss.md",
            safety_task="generator-run",
            pm_link="GEN-A",
        ),
        Fault(
            code="GEN_FAIL_TO_START",
            title="Utility loss on path A and the generator fails to start",
            asset="GEN-A",
            severity="CRITICAL",
            story=(
                "The grid drops on path A and GEN-A does not start. UPS-A runs on battery until "
                "it is flat, about eleven minutes later, then drops its output. Path B carries "
                "the whole IT load on its own. Nothing goes dark, because the site is 2N, but "
                "for those minutes one more fault would have taken the hall down."
            ),
            symptoms=(
                "Utility supply on path A reads zero and GEN-A is not running",
                "UPS-A on battery, charge falling fast",
                "UPS-A output lost, UPS-B carrying the full load",
            ),
            possible_causes=(
                "Weak or failed starter battery",
                "Fuel problem (empty day tank, blocked filter, air in the line)",
                "Generator left in manual or off mode after maintenance",
                "Control or start signal fault",
            ),
            missing_evidence=(
                "Generator controller alarm and mode at the time of the start request",
                "Starter battery voltage and age",
                "Fuel level in the day tank",
                "Date and result of the last generator test run",
            ),
            immediate_actions=(
                "Escalate at once: this is a loss of redundancy on the power side",
                "Confirm path B is healthy and below its rating",
                "Try a start only per EOP-001 and only if authorised",
                "Stop all planned work on path B",
            ),
            prevention=(
                "Never skip the monthly generator run",
                "Check the starter battery on every walkthrough round",
                "Lock the generator in AUTO after maintenance, with a second person checking",
            ),
            procedure="EOP-001-utility-power-loss.md",
            safety_task="generator-run",
            pm_link="GEN-A",
        ),
        Fault(
            code="SENSOR_DRIFT",
            title="Supply air sensor drift",
            asset="BMS-1",
            severity="MINOR",
            story=(
                "A supply air temperature sensor slowly starts to read higher and higher. The "
                "servers say the room is fine. Nothing is wrong with the cooling, but if someone "
                "trusted the sensor they might start changing setpoints for no reason."
            ),
            symptoms=(
                "Supply air reading drifts away from the server inlet readings",
                "No change in IT load, fan speed or inlet temperature",
            ),
            possible_causes=(
                "Sensor ageing or calibration drift",
                "Loose or corroded wiring",
                "Sensor moved, or something warm placed near it",
            ),
            missing_evidence=(
                "A reading from a calibrated handheld at the same spot",
                "Date of the last BMS calibration",
            ),
            immediate_actions=(
                "Do not change any setpoint based on this sensor alone",
                "Measure with a calibrated handheld and compare",
                "Raise a ticket to recalibrate or replace the sensor",
            ),
            prevention=(
                "Keep the semi-annual BMS calibration check on time",
                "Alarm when two sensors that should agree do not",
            ),
            procedure="SOP-001-daily-walkthrough.md",
            safety_task="sensor-check",
            pm_link="BMS-1",
        ),
    )
}


def get(code: str) -> Fault:
    """Find a fault by its code, or say which codes exist."""
    try:
        return CATALOG[code.upper()]
    except KeyError:
        raise KeyError(f"unknown fault {code!r}, try one of: {', '.join(CATALOG)}") from None
