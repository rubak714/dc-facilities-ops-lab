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
