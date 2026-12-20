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
        data = asdict(self)
        data["noise_cut_pct"] = round(self.noise_cut_pct, 1)
        return data
