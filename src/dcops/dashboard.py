# Code written by Claude (AI). Idea, direction and review: Rubaiya.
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

# Rubaiya's note: I wanted it to feel like a control room at 3 am. Calm colours, loud when it
# matters.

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
    """Turn a minute of the day into a position across the chart."""
    return PAD + (CHART_W - 2 * PAD) * minute / 1439


def _polyline(
    values: list[float], lo: float, hi: float, colour: str, width: float = 1.6, dash: str = ""
) -> str:
    """Draw one line on a chart from a list of readings."""

    def y(v: float) -> float:
        """Turn a reading into a height on the chart."""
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
        """Turn a reading into a height on the chart."""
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
        parts.append(_polyline(values, lo, hi, colour, 1.6 if n else 3.0, "7 5" if n else ""))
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
    """Find the time windows where a condition was true, to shade them."""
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
        """Draw one box (a piece of plant) on the power diagram."""
        return (
            f'<g id="{id_}" class="node"><rect x="{x}" y="{y}" width="{w}" height="46" rx="6"/>'
            f'<text x="{x + w / 2}" y="{y + 19}" class="nlabel">{label}</text>'
            f'<text x="{x + w / 2}" y="{y + 36}" class="nstate">·</text></g>'
        )

    def wire(id_: str, x1: int, y1: int, x2: int, y2: int) -> str:
        """Draw one wire between two boxes on the power diagram."""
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
    """Build a small HTML table."""
    if not rows:
        return f'<p class="muted">{escape(empty)}</p>'
    head = "".join(f"<th>{escape(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


_SEV_ICON = {"CRITICAL": "✕", "MAJOR": "!", "MINOR": "i", "INFO": "·"}


def _sev(sev: str) -> str:
    """Pick the colour class for an alarm severity."""
    return f'<span class="sev {sev.lower()}">{_SEV_ICON.get(sev, "·")} {escape(sev)}</span>'


def render(
    scenario: Scenario,
    events: list[AlarmEvent],
    pm_statuses: list[PmStatus],
    findings: list[Finding],
    m: Metrics,
    actions: list[str],
) -> str:
    """Build the whole dashboard page as one HTML string."""
    rows = scenario.rows
    c = PALETTE
    sev = m.alarms_by_severity
    tiles = [
        ("IT availability", f"{m.it_availability_pct:.3f} %", "ok"),
        (
            "Alarms raised",
            f"{sev['CRITICAL']} / {sev['MAJOR']} / {sev['MINOR']}",
            "bad" if sev["CRITICAL"] else ("warn" if sev["MAJOR"] else "ok"),
        ),
        ("Cooling at N", f"{m.redundancy_lost_min} min", "warn" if m.redundancy_lost_min else "ok"),
        (
            "Path A on generator",
            f"{m.on_generator_min} min",
            "warn" if m.on_generator_min else "ok",
        ),
        (
            "UPS-A output lost",
            f"{m.ups_a_output_lost_min} min",
            "bad" if m.ups_a_output_lost_min else "ok",
        ),
        ("PM compliance", f"{m.pm_compliance_pct} %", "warn" if m.pm_overdue else "ok"),
    ]
    tile_html = "".join(
        f'<div class="tile {cls}"><div class="tl">{escape(t)}</div><div class="tv">{escape(v)}</div></div>'
        for t, v, cls in tiles
    )

    crah_spans = [(a, b, c["amber"]) for a, b in _spans(rows, lambda r: r["crah_running"] < 4)]
    gen_spans = [(a, b, c["amber"]) for a, b in _spans(rows, lambda r: r["ats_a_on_gen"] == 1)]
    lost_spans = [(a, b, c["red"]) for a, b in _spans(rows, lambda r: r["ups_a_output_ok"] == 0)]
    charts = "".join(
        [
            _chart(
                "Server inlet and supply air temperature (°C)",
                [
                    ("inlet", [r["inlet_temp_c"] for r in rows], c["amber"]),
                    ("supply air sensor", [r["supply_air_sensor_c"] for r in rows], c["blue"]),
                ],
                14,
                32,
                "°C",
                limit=INLET_HIGH_C,
                spans=crah_spans,
            ),
            _chart(
                "UPS load per path (kW)",
                [
                    ("UPS-A", [r["ups_a_load_kw"] for r in rows], c["teal"]),
                    ("UPS-B", [r["ups_b_load_kw"] for r in rows], c["blue"]),
                ],
                0,
                scenario.site.ups_kw,
                "kW",
                limit=scenario.site.ups_kw * 0.9,
                spans=gen_spans + lost_spans,
            ),
            _chart(
                "UPS-A battery charge (%)",
                [("battery", [r["ups_a_battery_pct"] for r in rows], c["teal"])],
                0,
                100,
                "%",
                limit=25,
            ),
        ]
    )

    alarm_rows = [
        [
            f'<span data-min="{int(e.timestamp[11:13]) * 60 + int(e.timestamp[14:16])}">{e.clock}</span>',
            "▲ raise" if e.event == "RAISE" else "▽ clear",
            f"<code>{escape(e.alarm)}</code>",
            _sev(e.severity),
            escape(e.advice),
        ]
        for e in events
    ]
    status_icon = {"OVERDUE": "✕ OVERDUE", "DUE_SOON": "! DUE SOON", "OK": "✓ OK"}
    pm_rows = [
        [
            f'<span class="st {s.status.lower()}">{status_icon[s.status]}</span>',
            escape(s.task.asset_id),
            escape(s.task.pm_task),
            f'<span class="nw">{s.due_date.isoformat()}</span>',
            f'<span class="nw">{s.days_left:+d} d</span>',
        ]
        for s in pm_statuses
        if s.status != "OK"
    ]
    round_rows = [
        [escape(f.asset_id), escape(f.reading), f"<b>{escape(f.value)}</b>", escape(f.limit)]
        for f in findings
    ]
    replay = json.dumps([[r[k] for k in _REPLAY_FIELDS] for r in rows], separators=(",", ":"))
    fields = json.dumps(list(_REPLAY_FIELDS))
    start_minute = next(
        (i for i, r in enumerate(rows) if r["utility_a_ok"] == 0 or r["crah_running"] < 4), 0
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DC Facilities Ops Lab · {escape(scenario.name)}</title>
<style>
:root {{ --ink:{c["ink"]}; --panel:{c["panel"]}; --line:{c["line"]}; --teal:{c["teal"]}; --amber:{c["amber"]}; --red:{c["red"]}; --blue:{c["blue"]}; --text:{c["text"]}; --muted:{c["muted"]}; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--ink); color:var(--text); font:14px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; }}
header {{ padding:18px 26px 10px; border-bottom:3px solid var(--amber); background:repeating-linear-gradient(135deg,#0E2830 0 14px,#0B1F26 14px 28px); }}
h1 {{ margin:0; font-size:22px; letter-spacing:.5px; }} h1 b {{ color:var(--teal); }}
.sub {{ color:var(--muted); margin-top:2px; }}
main {{ padding:18px 26px 40px; display:grid; gap:18px; }}
section {{ background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:14px 16px; }}
h2 {{ margin:0 0 10px; font-size:13px; text-transform:uppercase; letter-spacing:1.5px; color:var(--teal); }}
.tiles {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; }}
.tile {{ background:var(--panel); border:1px solid var(--line); border-left:6px solid var(--teal); border-radius:8px; padding:10px 12px; }}
.tile.warn {{ border-left-color:var(--amber); }} .tile.bad {{ border-left-color:var(--red); }}
.tl {{ color:var(--muted); font-size:12px; }} .tv {{ font-size:22px; font-weight:700; font-variant-numeric:tabular-nums; }}
.mimic {{ width:100%; height:auto; }}
.node rect {{ fill:#0E2830; stroke:var(--teal); stroke-width:2; }}
.node.warn rect {{ stroke:var(--amber); fill:#2B2410; }} .node.bad rect {{ stroke:var(--red); fill:#2E1512; }} .node.off rect {{ stroke:#4B6A70; fill:#10262D; stroke-dasharray:5 4; }}
.nlabel {{ fill:var(--text); font-size:13px; font-weight:700; text-anchor:middle; }}
.nstate {{ fill:var(--muted); font-size:11px; text-anchor:middle; }}
.wire {{ stroke:var(--teal); stroke-width:4; }} .wire.dead {{ stroke:#4B6A70; stroke-dasharray:6 6; }} .wire.gen {{ stroke:var(--amber); }}
.replay {{ display:flex; align-items:center; gap:12px; margin-top:8px; }}
.replay input {{ flex:1; accent-color:var(--amber); }}
.replay output {{ font:700 18px ui-monospace,monospace; color:var(--amber); min-width:56px; }}
figure {{ margin:0 0 6px; }} figcaption {{ color:var(--muted); font-size:12px; }}
.chart {{ width:100%; height:auto; }} .grid {{ stroke:var(--line); }} .tick {{ fill:var(--muted); font-size:10px; }}
.cursor {{ stroke:var(--amber); stroke-width:1.5; }}
table {{ width:100%; border-collapse:collapse; }} th,td {{ text-align:left; padding:6px 8px; border-bottom:1px solid var(--line); vertical-align:top; }}
th {{ color:var(--muted); font-weight:600; font-size:12px; }}
tr.future {{ opacity:.35; }}
code {{ color:var(--text); background:#0B1F26; padding:1px 5px; border-radius:4px; }}
.sev,.st {{ font-weight:700; white-space:nowrap; }}
.sev.critical,.st.overdue {{ color:var(--red); }} .sev.major,.st.due_soon {{ color:var(--amber); }} .sev.minor {{ color:var(--blue); }} .st.ok {{ color:var(--teal); }}
.two {{ display:grid; grid-template-columns:1fr 1fr; gap:18px; }} @media (max-width:900px) {{ .two {{ grid-template-columns:1fr; }} }}
.nw {{ white-space:nowrap; }} ol li {{ margin-bottom:6px; }} .muted {{ color:var(--muted); }}
footer {{ color:var(--muted); padding:0 26px 30px; font-size:12px; }}
</style>
</head>
<body>
<header>
<h1>⚡ <b>DC Facilities Ops Lab</b> · site view</h1>
<div class="sub">{escape(scenario.site.name)} · scenario <b>{escape(scenario.name)}</b> (seed {scenario.seed}) · {scenario.start:%Y-%m-%d} · simulated data, training only</div>
</header>
<main>
<div class="tiles">{tile_html}</div>
<section>
<h2>Mimic panel · replay the day</h2>
{_mimic()}
<div class="replay"><label for="t">Time</label><input id="t" type="range" min="0" max="{len(rows) - 1}" value="{start_minute}"><output id="tv">00:00</output></div>
</section>
<section><h2>Trends</h2>{charts}</section>
<section><h2>Alarm log</h2>{_table(["Time", "Event", "Alarm", "Severity", "What to do"], alarm_rows, "No alarms all day.")}</section>
<div class="two">
<section><h2>Maintenance that needs attention</h2>{_table(["Status", "Asset", "Task", "Due", "Days"], pm_rows, "Every PM task is on time.")}</section>
<section><h2>Walkthrough round findings</h2>{_table(["Asset", "Reading", "Value", "Limit"], round_rows, "Every reading inside its limits.")}</section>
</div>
<section><h2>Recommended actions</h2><ol>{"".join(f"<li>{escape(a)}</li>" for a in actions) or "<li>Nothing to do. Enjoy the coffee.</li>"}</ol></section>
</main>
<footer>Made with dcops {__version__}. Status is shown with an icon and a word as well as a colour.</footer>
<script>
const F = {fields}, D = {replay};
const $ = id => document.getElementById(id);
function set(id, cls, text) {{ const g = $(id); if (!g) return; g.setAttribute("class", "node " + cls); g.querySelector(".nstate").textContent = text; }}
function wire(id, cls) {{ const w = $(id); if (w) w.setAttribute("class", "wire " + cls); }}
function show(i) {{
  const r = Object.fromEntries(F.map((k, j) => [k, D[i][j]]));
  const hh = String(Math.floor(i / 60)).padStart(2, "0"), mm = String(i % 60).padStart(2, "0");
  $("tv").textContent = hh + ":" + mm;
  set("clock", "", hh + ":" + mm);
  set("util-a", r.utility_a_ok ? "" : "bad", r.utility_a_ok ? "✓ supply OK" : "✕ supply lost");
  wire("w-util-a", r.utility_a_ok ? "" : "dead");
  set("gen-a", r.ats_a_on_gen ? "warn" : (r.gen_a_running ? "warn" : "off"), r.ats_a_on_gen ? "! on load, fuel " + r.gen_a_fuel_pct.toFixed(0) + "%" : (r.gen_a_running ? "! running" : (r.utility_a_ok ? "· standby" : "✕ not running")));
  wire("w-gen-a", r.ats_a_on_gen ? "gen" : "dead");
  set("ats-a", r.ats_a_on_gen ? "warn" : (r.utility_a_ok ? "" : "bad"), r.ats_a_on_gen ? "! on generator" : (r.utility_a_ok ? "✓ normal" : "✕ no source"));
  const upsCls = !r.ups_a_output_ok ? "bad" : (r.ups_a_on_battery ? "warn" : "");
  set("ups-a", upsCls, !r.ups_a_output_ok ? "✕ output lost" : (r.ups_a_on_battery ? "! battery " + r.ups_a_battery_pct.toFixed(0) + "%" : "✓ " + r.ups_a_load_kw.toFixed(1) + " kW"));
  wire("w-ats-a", r.utility_a_ok || r.ats_a_on_gen ? (r.ats_a_on_gen ? "gen" : "") : "dead");
  wire("w-ups-a", r.ups_a_output_ok ? "" : "dead"); wire("w-pdu-a", r.ups_a_output_ok ? "" : "dead");
  set("pdu-a", r.ups_a_output_ok ? "" : "off", r.ups_a_output_ok ? "✓ energised" : "· no supply");
  set("util-b", "", "✓ supply OK"); set("ats-b", "", "✓ normal"); set("pdu-b", "", "✓ energised");
  const bPct = 100 * r.ups_b_load_kw / {scenario.site.ups_kw};
  set("ups-b", bPct > 90 ? "bad" : (bPct > 50 ? "warn" : ""), (bPct > 50 ? "! " : "✓ ") + r.ups_b_load_kw.toFixed(1) + " kW");
  set("it", r.ups_a_output_ok ? "" : "warn", r.ups_a_output_ok ? "✓ fed by A + B" : "! fed by B only");
  for (let n = 1; n <= 4; n++) {{ const tripped = n === 2 && r.crah_running < 4; set("crah-" + n, tripped ? "bad" : "", tripped ? "✕ tripped" : "✓ running"); }}
  const t = r.inlet_temp_c; set("inlet", t > {INLET_HIGH_C} ? "bad" : (t > 25 ? "warn" : ""), (t > {INLET_HIGH_C} ? "✕ " : "✓ ") + t.toFixed(1) + " °C");
  const x = {PAD} + ({CHART_W} - 2 * {PAD}) * i / 1439;
  document.querySelectorAll(".cursor").forEach(l => {{ l.setAttribute("x1", x); l.setAttribute("x2", x); }});
  document.querySelectorAll("[data-min]").forEach(s => s.closest("tr").classList.toggle("future", +s.dataset.min > i));
}}
$("t").addEventListener("input", e => show(+e.target.value));
show(+$("t").value);
</script>
</body>
</html>
"""
