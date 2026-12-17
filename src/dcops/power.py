"""Power maths for a simplified data centre electrical chain.

All formulas assume balanced three-phase loads at 400 V line to line, the
standard low voltage in Germany. This is a learning tool, not a design tool:
real sites use the manufacturer data and a qualified electrical engineer.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass

SQRT3 = math.sqrt(3)
LINE_VOLTAGE_V = 400.0
PHASE_VOLTAGE_V = 230.0
VOLTAGE_TOLERANCE = 0.10  # EN 50160 allows +/- 10 % on the public grid
