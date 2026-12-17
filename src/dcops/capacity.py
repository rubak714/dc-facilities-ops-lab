"""Build-out planning: how many new racks fit before a limit is reached?

Three limits are checked, and the one that runs out first wins:

1. One UPS path must carry all the load (2N), in kW.
2. The same, in kVA (power factor matters).
3. Cooling must cope with one unit failed (N+1).

A planning margin (10 % by default) is kept spare on every limit.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass

from dcops import power


@dataclass(frozen=True)
class BuildOut:
    current_it_kw: float
    rack_kw: float
    limits_kw: dict[str, float]
    binding_constraint: str
    spare_kw: float
    new_racks: int
    it_kw_after: float
    ups_check_after: power.UpsCheck

    def to_dict(self) -> dict:
        d = asdict(self)
        d["ups_check_after"] = self.ups_check_after.to_dict()
        return d
