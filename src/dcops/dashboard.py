"""The site dashboard: one HTML file that looks like a BMS control room screen.

* A **mimic panel** of both power paths and the cooling plant, the way a
  real BMS draws them. Drag the slider to replay the day minute by minute
  and watch the generator start, the ATS move and the cooling units trip.
* Trend charts drawn as plain SVG, with the alarm limits on them.
* The alarm log, late maintenance, round findings and recommended actions.

No internet, no JavaScript libraries, no build step. Every status has an
icon and a word as well as a colour, so it still works for people who
cannot tell red from green, and in a black and white printout.
"""

from __future__ import annotations

import json
from html import escape

from dcops import __version__
from dcops.alarms import INLET_HIGH_C, AlarmEvent
from dcops.pm import PmStatus
from dcops.rounds import Finding
from dcops.simulate import Scenario
from dcops.summary import Metrics

PALETTE = {
    "ink": "#0B1F26",
    "panel": "#12313B",
    "line": "#23505C",
    "teal": "#1FC8B5",
    "amber": "#FFB000",
    "red": "#FF5A4E",
    "blue": "#4EA8FF",
    "text": "#E8F1F2",
    "muted": "#8FB3BA",
}

CHART_W, CHART_H, PAD = 960, 170, 34

# fields the replay slider needs, kept short to keep the file small
_REPLAY_FIELDS = (
    "utility_a_ok",
    "gen_a_running",
    "ats_a_on_gen",
    "ups_a_on_battery",
    "ups_a_battery_pct",
    "ups_a_output_ok",
    "ups_a_load_kw",
    "ups_b_load_kw",
    "crah_running",
    "inlet_temp_c",
    "gen_a_fuel_pct",
)


def _x(minute: int) -> float:
    return PAD + (CHART_W - 2 * PAD) * minute / 1439


def _polyline(
    values: list[float], lo: float, hi: float, colour: str, width: float = 1.6, dash: str = ""
) -> str:
    def y(v: float) -> float:
        return CHART_H - PAD + (v - lo) / (hi - lo) * -(CHART_H - 2 * PAD)

    pts = " ".join(f"{_x(i):.1f},{y(v):.1f}" for i, v in enumerate(values))
    dashed = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<polyline fill="none" stroke="{colour}" stroke-width="{width}"{dashed} points="{pts}"/>'
    )
