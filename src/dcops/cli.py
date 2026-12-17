"""The ``dcops`` command line.

dcops brief                         # the shift briefing: what needs me today?
dcops alarms --scenario gen-fail    # what did the BMS see, and was it right?
dcops power --load 34 --pf 0.8      # can one UPS path carry it?
dcops incident -o out/incidents     # incident reports, straight from the data
dcops dashboard -o out/site.html    # the whole site on one screen
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path

from dcops import (
    __version__,
    alarms,
    cabling,
    capacity,
    contractors,
    cooling,
    faults,
    incidents,
    pm,
    power,
    rca,
    rounds,
    safety,
    simulate,
    sla,
    summary,
    training,
)
from dcops.site import DEFAULT_SITE
from dcops.term import Style, gauge

SIM_DAY = date(2026, 12, 1)  # the simulated day; PM and training are judged on it


# ------------------------------------------------------------------------- helpers


def _scenario(args: argparse.Namespace) -> simulate.Scenario:
    return simulate.build_scenario(args.scenario, seed=args.seed)


def _banner(s: Style, scenario: simulate.Scenario | None = None) -> None:
    parts = [s(f"dcops {__version__}", "bold", "teal"), DEFAULT_SITE.name]
    if scenario is not None:
        parts.append(f"scenario {s(scenario.name, 'amber')} (seed {scenario.seed})")
        parts.append(f"{scenario.start:%Y-%m-%d}")
    print(f" {s('·', 'dim')} ".join(parts))
    print()


def _heading(s: Style, text: str) -> None:
    print(s(f"▌ {text}", "bold", "teal"))


def _pm(args: argparse.Namespace) -> list[pm.PmStatus]:
    return pm.pm_status(pm.load_register(getattr(args, "register", None)), SIM_DAY)


# ------------------------------------------------------------------------- commands


def cmd_scenarios(args: argparse.Namespace, s: Style) -> int:
    for name, blurb in simulate.SCENARIOS.items():
        print(f"  {s(name.ljust(13), 'bold', 'amber')} {blurb}")
    return 0


def cmd_faults(args: argparse.Namespace, s: Style) -> int:
    for code, fault in faults.CATALOG.items():
        print(f"  {s.severity(fault.severity, 8)} {s(code.ljust(18), 'bold')} {fault.title}")
    return 0
