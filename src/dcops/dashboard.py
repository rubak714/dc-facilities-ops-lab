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


def _mimic() -> str:
    """The one-line diagram. Each box has an id the replay script updates."""

    def box(id_: str, x: int, y: int, label: str, w: int = 112) -> str:
        return (
            f'<g id="{id_}" class="node"><rect x="{x}" y="{y}" width="{w}" height="46" rx="6"/>'
            f'<text x="{x + w / 2}" y="{y + 19}" class="nlabel">{label}</text>'
            f'<text x="{x + w / 2}" y="{y + 36}" class="nstate">·</text></g>'
        )

    def wire(id_: str, x1: int, y1: int, x2: int, y2: int) -> str:
        return f'<line id="{id_}" class="wire" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'

    parts = [
        '<svg viewBox="0 0 960 300" class="mimic" role="img" aria-label="Power and cooling mimic">'
    ]
    for path, y in (("a", 30), ("b", 140)):
        p = path.upper()
        parts += [
            wire(f"w-util-{path}", 132, y + 23, 230, y + 23),
            wire(f"w-ats-{path}", 342, y + 23, 420, y + 23),
            wire(f"w-ups-{path}", 532, y + 23, 610, y + 23),
            wire(f"w-pdu-{path}", 722, y + 23, 800, y + 23 + (40 if path == "a" else -40)),
            box(f"util-{path}", 20, y, f"Utility {p}"),
            box(f"ats-{path}", 230, y, f"ATS-{p}"),
            box(f"ups-{path}", 420, y, f"UPS-{p}"),
            box(f"pdu-{path}", 610, y, f"PDU-{p}"),
        ]
    parts += [
        wire("w-gen-a", 286, 115, 286, 76),
        box("gen-a", 230, 92, "GEN-A").replace('y="92"', 'y="92"'),
        box("it", 800, 85, "IT load", 140),
    ]
    for i in range(4):
        parts.append(box(f"crah-{i + 1}", 20 + i * 150, 240, f"CRAH-{i + 1}", 130))
    parts.append(box("inlet", 640, 240, "Inlet temp", 140))
    parts.append(box("clock", 800, 240, "Time", 140))
    parts.append("</svg>")
    return "".join(parts)


def _table(headers: list[str], rows: list[list[str]], empty: str) -> str:
    if not rows:
        return f'<p class="muted">{escape(empty)}</p>'
    head = "".join(f"<th>{escape(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


_SEV_ICON = {"CRITICAL": "✕", "MAJOR": "!", "MINOR": "i", "INFO": "·"}


def _sev(sev: str) -> str:
    return f'<span class="sev {sev.lower()}">{_SEV_ICON.get(sev, "·")} {escape(sev)}</span>'
