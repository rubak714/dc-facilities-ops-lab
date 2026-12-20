# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Build-out planning: how many new racks fit before a limit is reached?

Three limits are checked, and the one that runs out first wins:

1. One UPS path must carry all the load (2N), in kW.
2. The same, in kVA (power factor matters).
3. Cooling must cope with one unit failed (N+1).

A planning margin (10 % by default) is kept spare on every limit.
"""

# Rubaiya's note: First time I saw kVA run out before kW, I laughed. Power factor wins again.

from __future__ import annotations

import math
from dataclasses import asdict, dataclass

from dcops import power


@dataclass(frozen=True)
class BuildOut:
    """The answer to: how many more racks fit, and which limit stops us?"""

    current_it_kw: float
    rack_kw: float
    limits_kw: dict[str, float]
    binding_constraint: str
    spare_kw: float
    new_racks: int
    it_kw_after: float
    ups_check_after: power.UpsCheck

    def to_dict(self) -> dict:
        """Turn this into a plain dictionary, ready for JSON."""
        d = asdict(self)
        d["ups_check_after"] = self.ups_check_after.to_dict()
        return d


def racks_that_fit(
    current_it_kw: float,
    rack_kw: float,
    power_factor: float,
    ups_kw: float,
    ups_kva: float,
    cooling_unit_kw: float,
    cooling_units: int,
    other_heat_kw: float = 0.0,
    margin: float = 0.10,
) -> BuildOut:
    """Count how many extra racks fit before the first limit (UPS or cooling) is reached."""
    if rack_kw <= 0:
        raise ValueError("rack load must be positive")
    if not 0 <= margin < 1:
        raise ValueError("margin must be between 0 and 1")
    usable = 1 - margin
    limits = {
        "UPS kW": ups_kw * usable,
        "UPS kVA": ups_kva * usable * power_factor,
        "Cooling N+1": cooling_unit_kw * (cooling_units - 1) * usable - other_heat_kw,
    }
    binding = min(limits, key=limits.get)
    spare = limits[binding] - current_it_kw
    racks = max(0, math.floor(spare / rack_kw))
    after = current_it_kw + racks * rack_kw
    return BuildOut(
        current_it_kw=current_it_kw,
        rack_kw=rack_kw,
        limits_kw={k: round(v, 1) for k, v in limits.items()},
        binding_constraint=binding,
        spare_kw=round(spare, 1),
        new_racks=racks,
        it_kw_after=round(after, 1),
        ups_check_after=power.ups_path_check(after, power_factor, ups_kva, ups_kw),
    )
