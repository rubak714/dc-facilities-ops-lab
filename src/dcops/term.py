# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tiny terminal styling helpers. No dependencies, respects NO_COLOR.

The palette is the control room palette of this project: teal for healthy
plant, amber for warnings, red for critical, blue for cooling.
"""

# Rubaiya's note: Amber means look, red means act. I chose these colours for that control room feel.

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


class Style:
    """Colours for the terminal, switched off when colour is not wanted."""

    def __init__(self, enabled: bool | None = None) -> None:
        """Decide whether to use colour."""
        if enabled is None:
            if "NO_COLOR" in os.environ:
                enabled = False
            elif os.environ.get("FORCE_COLOR"):
                enabled = True  # handy for CI logs and screenshots
            else:
                enabled = sys.stdout.isatty()
        self.enabled = enabled

    def __call__(self, text: str, *styles: str) -> str:
        """Colour a piece of text (or leave it plain)."""
        if not self.enabled or not styles:
            return text
        codes = ";".join(_CODES[s] for s in styles)
        return f"\033[{codes}m{text}\033[0m"

    def severity(self, sev: str, width: int = 0) -> str:
        """Print an alarm severity in its colour."""
        return self(sev.ljust(width), "bold", SEVERITY_STYLE.get(sev, "grey"))

    def status(self, status: str, width: int = 0) -> str:
        """Print a status such as OK or FAIL in its colour."""
        return self(status.ljust(width), "bold", STATUS_STYLE.get(status, "grey"))

    def yes_no(self, ok: bool, yes: str = "yes", no: str = "NO") -> str:
        """Print a green yes or a red no."""
        return self(yes, "bold", "teal") if ok else self(no, "bold", "red")


def gauge(fraction: float, width: int = 20) -> str:
    """A loading gauge like the ones on a UPS front panel: ▰▰▰▰▱▱▱."""
    fraction = min(max(fraction, 0.0), 1.0)
    filled = round(fraction * width)
    return "▰" * filled + "▱" * (width - filled)
