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
