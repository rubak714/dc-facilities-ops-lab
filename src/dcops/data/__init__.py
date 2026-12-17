"""Example data shipped with the package: an asset register and a walkthrough round."""

from __future__ import annotations

import csv
from importlib import resources


def read_bundled(name: str) -> list[dict]:
    """Read one of the bundled CSV files, for example ``assets.csv``."""
    text = resources.files(__package__).joinpath(name).read_text(encoding="utf-8")
    return list(csv.DictReader(text.splitlines()))
