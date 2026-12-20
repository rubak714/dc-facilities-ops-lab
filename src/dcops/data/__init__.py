# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Example data shipped with the package: an asset register and a walkthrough round."""

# Rubaiya's note: Small loader, big job: it keeps the example data inside the package.

from __future__ import annotations

import csv
from importlib import resources


def read_bundled(name: str) -> list[dict]:
    """Read one of the bundled CSV files, for example ``assets.csv``."""
    text = resources.files(__package__).joinpath(name).read_text(encoding="utf-8")
    return list(csv.DictReader(text.splitlines()))
