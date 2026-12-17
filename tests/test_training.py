"""Tests for the training matrix."""

from datetime import date

from dcops import training

TODAY = date(2026, 12, 1)


def tech(name="A", shift="X", **comps):
    row = {"technician": name, "shift": shift}
    row.update({c: "" for c in training.COMPETENCES})
    row.update(comps)
    return row
