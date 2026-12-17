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


def _chart(
    title: str,
    series: list[tuple[str, list[float], str]],
    lo: float,
    hi: float,
    unit: str,
    limit: float | None = None,
    spans: list[tuple[int, int, str]] | None = None,
) -> str:
    """A small SVG line chart over the 24 h day."""

    def y(v: float) -> float:
        return CHART_H - PAD + (v - lo) / (hi - lo) * -(CHART_H - 2 * PAD)

    parts = [
        f'<svg viewBox="0 0 {CHART_W} {CHART_H}" role="img" aria-label="{escape(title)}" '
        'class="chart">'
    ]
    for start, end, colour in spans or []:
        parts.append(
            f'<rect x="{_x(start):.1f}" y="{PAD - 8}" width="{max(_x(end) - _x(start), 2):.1f}" '
            f'height="{CHART_H - 2 * PAD + 8}" fill="{colour}" opacity="0.16"/>'
        )
    for hour in range(0, 25, 3):
        x = _x(min(hour * 60, 1439))
        parts.append(
            f'<line x1="{x:.1f}" y1="{PAD - 8}" x2="{x:.1f}" y2="{CHART_H - PAD}" class="grid"/>'
        )
        parts.append(f'<text x="{x:.1f}" y="{CHART_H - 12}" class="tick">{hour:02d}:00</text>')
    for v in (lo, (lo + hi) / 2, hi):
        parts.append(f'<text x="4" y="{y(v) + 4:.1f}" class="tick">{v:g}</text>')
    if limit is not None:
        parts.append(
            f'<line x1="{PAD}" y1="{y(limit):.1f}" x2="{CHART_W - PAD}" y2="{y(limit):.1f}" '
            f'stroke="{PALETTE["red"]}" stroke-dasharray="6 4"/>'
            f'<text x="{CHART_W - PAD - 4}" y="{y(limit) - 5:.1f}" class="tick" '
            f'text-anchor="end" fill="{PALETTE["red"]}">limit {limit:g} {unit}</text>'
        )
    for n, (_, values, colour) in enumerate(series):
        # the second line is dashed so two equal lines (A and B sharing load) both show
        parts.append(_polyline(values, lo, hi, colour, dash="7 5" if n else ""))
    legend_x = PAD + 6
    for name, _, colour in series:
        parts.append(
            f'<rect x="{legend_x}" y="6" width="12" height="4" fill="{colour}"/>'
            f'<text x="{legend_x + 16}" y="12" class="tick">{escape(name)}</text>'
        )
        legend_x += 26 + 7 * len(name)
    parts.append(
        f'<line class="cursor" x1="{_x(0):.1f}" y1="{PAD - 8}" x2="{_x(0):.1f}" '
        f'y2="{CHART_H - PAD}"/>'
    )
    parts.append("</svg>")
    return f"<figure><figcaption>{escape(title)}</figcaption>{''.join(parts)}</figure>"


def _spans(rows: list[dict], test) -> list[tuple[int, int]]:
    spans, start = [], None
    for i, r in enumerate(rows):
        if test(r) and start is None:
            start = i
        elif not test(r) and start is not None:
            spans.append((start, i))
            start = None
    if start is not None:
        spans.append((start, len(rows) - 1))
    return spans
