"""Tiny terminal styling helpers. No dependencies, respects NO_COLOR.

The palette is the control room palette of this project: teal for healthy
plant, amber for warnings, red for critical, blue for cooling.
"""

from __future__ import annotations

import os
import sys

_CODES = {
    "bold": "1",
    "dim": "2",
    "red": "38;5;203",
    "amber": "38;5;214",
    "teal": "38;5;37",
    "blue": "38;5;75",
    "grey": "38;5;245",
    "white": "97",
}

SEVERITY_STYLE = {"CRITICAL": "red", "MAJOR": "amber", "MINOR": "blue", "INFO": "grey"}
STATUS_STYLE = {
    "OK": "teal",
    "DUE_SOON": "amber",
    "OVERDUE": "red",
    "PASS": "teal",
    "FAIL": "red",
    "LOW": "blue",
    "HIGH": "red",
}
