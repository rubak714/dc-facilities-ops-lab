"""Tests for the walkthrough round checker."""

from dcops import rounds


def reading(asset, name, value, unit=""):
    return {"time": "08:00", "asset_id": asset, "reading": name, "value": str(value), "unit": unit}
