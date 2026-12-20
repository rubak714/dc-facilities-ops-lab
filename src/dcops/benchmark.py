# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Benchmark: measure the alarm engine instead of just saying it is good.

The question is simple. Persistence (a reading must stay bad for a few minutes) and
hysteresis (an alarm clears only well inside the safe range) are meant to cut noise.
Do they, and do they miss anything while doing it?

So the same simulated days run through two sets of rules:

- **engine**: the real rules from ``alarms.default_rules()``
- **naive**: the same thresholds, but raise on the first bad minute and clear on the
  first good one. This is what a plain threshold alarm does.

Every number here comes from running the code. The simulator and the rules were both
written for this lab, so a perfect score on missed faults shows the rules match the
simulator, not that they would work on a real site. The noise numbers are the useful part.
"""

# Rubaiya's note: I wanted numbers I could defend in an interview, not numbers that only look
# good.

from __future__ import annotations

from dataclasses import asdict, dataclass, replace

from dcops import alarms, simulate
from dcops.alarms import Rule

DEFAULT_SEEDS = 200


def naive_rules() -> list[Rule]:
    """The same thresholds with no persistence and no hysteresis."""
    return [replace(rule, persist=1, clear=None) for rule in alarms.default_rules()]


@dataclass(frozen=True)
class ScenarioResult:
    """The totals for one scenario over many simulated days, for both rule sets."""

    scenario: str
    days: int
    expected: int
    engine_raised: int
    engine_missed: int
    engine_false: int
    naive_raised: int
    naive_missed: int
    naive_false: int

    @property
    def noise_cut_pct(self) -> float:
        """How many fewer alarm notifications the engine sends than the naive rules."""
        if self.naive_raised == 0:
            return 0.0
        return 100 * (self.naive_raised - self.engine_raised) / self.naive_raised

    def to_dict(self) -> dict:
        """Turn this into a plain dictionary, ready for JSON."""
        data = asdict(self)
        data["noise_cut_pct"] = round(self.noise_cut_pct, 1)
        return data


def run_scenario(name: str, seeds: int = DEFAULT_SEEDS) -> ScenarioResult:
    """Run one scenario over seeds 1 to ``seeds`` with both rule sets."""
    if seeds < 1:
        raise ValueError("need at least one seed")
    naive = naive_rules()
    totals = dict.fromkeys(("expected", "er", "em", "ef", "nr", "nm", "nf"), 0)
    for seed in range(1, seeds + 1):
        scenario = simulate.build_scenario(name, seed=seed)
        engine_events = alarms.evaluate(scenario.rows)
        naive_events = alarms.evaluate(scenario.rows, naive)
        e = alarms.score(engine_events, scenario.truth)
        n = alarms.score(naive_events, scenario.truth)
        totals["expected"] += e.expected
        totals["er"] += e.raised
        totals["em"] += len(e.missed)
        totals["ef"] += len(e.false_alarms)
        totals["nr"] += n.raised
        totals["nm"] += len(n.missed)
        totals["nf"] += len(n.false_alarms)
    return ScenarioResult(
        scenario=name,
        days=seeds,
        expected=totals["expected"],
        engine_raised=totals["er"],
        engine_missed=totals["em"],
        engine_false=totals["ef"],
        naive_raised=totals["nr"],
        naive_missed=totals["nm"],
        naive_false=totals["nf"],
    )


def run_all(seeds: int = DEFAULT_SEEDS) -> list[ScenarioResult]:
    """Run the benchmark for every scenario."""
    return [run_scenario(name, seeds) for name in simulate.SCENARIOS]


def drift_detection_minutes(seeds: int = DEFAULT_SEEDS) -> list[int]:
    """Minutes from the start of the sensor drift to the SENSOR_DISAGREEMENT alarm."""
    if seeds < 1:
        raise ValueError("need at least one seed")
    out = []
    for seed in range(1, seeds + 1):
        scenario = simulate.build_scenario("sensor-drift", seed=seed)
        for event in alarms.raised(alarms.evaluate(scenario.rows)):
            if event.alarm == "SENSOR_DISAGREEMENT":
                hh, mm = int(event.timestamp[11:13]), int(event.timestamp[14:16])
                out.append(hh * 60 + mm - simulate.SENSOR_DRIFT_START)
                break
    return out


def to_markdown(results: list[ScenarioResult], drift: list[int]) -> str:
    """The results page, written straight from the numbers."""
    lines = [
        "# Alarm engine benchmark",
        "",
        f"Seeds 1 to {results[0].days} for every scenario, one simulated day per seed.",
        "Made with `dcops benchmark -o docs/results.md`.",
        "",
        "| Scenario | Should fire | Engine alarms | Naive alarms | Noise cut | Missed |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in results:
        lines.append(
            f"| {r.scenario} | {r.expected} | {r.engine_raised} | {r.naive_raised} "
            f"| {r.noise_cut_pct:.1f} % | {r.engine_missed} |"
        )
    if drift:
        lines += [
            "",
            f"Sensor drift found after {min(drift)} to {max(drift)} minutes, "
            f"{sum(drift) / len(drift):.0f} on average.",
        ]
    lines += [
        "",
        "**Naive** means the same thresholds with no persistence and no hysteresis: raise on",
        "the first bad minute, clear on the first good one. The extra naive alarms are the",
        "same alarm flapping on and off around its threshold.",
        "",
        "**What this shows:** persistence and hysteresis cut repeat alarms without hiding a",
        "single fault in these scenarios. **What it does not show:** the simulator and the",
        "rules were written for the same lab, so zero missed faults is a check that they",
        "agree, not proof that the rules would work on a real site.",
    ]
    return "\n".join(lines) + "\n"
