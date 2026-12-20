# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the offline dashboard."""

# Rubaiya's note: Yes, there is a test for an asset called <script>. Data can be cheeky.

from datetime import date

from dcops import alarms, dashboard, pm, rounds, simulate, summary
from dcops.rounds import Finding


def render(name="full-day", findings=None):
    s = simulate.build_scenario(name)
    ev = alarms.evaluate(s.rows)
    st = pm.pm_status(pm.load_register(), date(2026, 12, 1))
    f = rounds.check_round(rounds.load_round()) if findings is None else findings
    m = summary.metrics(s, ev, st, pm.compliance_pct(st), f)
    return dashboard.render(s, ev, st, f, m, summary.recommended_actions(m, ev, st, f))


def test_single_offline_file():
    html = render()
    assert html.startswith("<!doctype html>")
    assert "http://" not in html and "https://" not in html
    assert "<script src" not in html


def test_has_every_section():
    html = render()
    for part in ("Mimic panel", "Trends", "Alarm log", "Recommended actions", 'id="gen-a"'):
        assert part in html


def test_status_is_more_than_colour():
    html = render()
    assert "✕ OVERDUE" in html
    assert "✕ CRITICAL" in html


def test_data_is_escaped():
    evil = Finding("<script>alert(1)</script>", "x", "1", "0 to 0", "why")
    html = render(findings=[evil])
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_replay_slider_starts_at_the_first_fault():
    assert 'value="360"' in render("crah-trip")
    assert 'value="840"' in render("gen-fail")


def test_spans():
    rows = [{"v": v} for v in (0, 1, 1, 0, 1)]
    assert dashboard._spans(rows, lambda r: r["v"] == 1) == [(1, 3), (4, 4)]
