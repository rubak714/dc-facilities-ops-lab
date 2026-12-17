"""Low voltage cabling checks: copper and fibre.

Facilities teams also look after the structured cabling that connects the
building systems (BMS controllers, meters, cameras) and often the data
hall. Two rules of thumb do most of the work:

* **Copper (twisted pair):** a channel is at most 100 m, made of a 90 m
  permanent link plus up to 10 m of patch cords (ISO/IEC 11801, TIA-568).
* **Fibre:** add up every loss on the way (fibre length, connectors,
  splices). The total must stay below what the application allows. The
  default per-item losses are the usual TIA-568 maximum values.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from dcops.data import read_bundled

COPPER_CHANNEL_MAX_M = 100.0
COPPER_PERMANENT_LINK_MAX_M = 90.0

FIBRE_LOSS_DB_PER_KM = {"OM3@850": 3.5, "OM4@850": 3.5, "OS2@1310": 1.0, "OS2@1550": 1.0}
CONNECTOR_PAIR_LOSS_DB = 0.75
SPLICE_LOSS_DB = 0.3
