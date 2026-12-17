"""Tests for the training matrix."""

from datetime import date

from dcops import training

TODAY = date(2026, 12, 1)


def tech(name="A", shift="X", **comps):
    row = {"technician": name, "shift": shift}
    row.update({c: "" for c in training.COMPETENCES})
    row.update(comps)
    return row


def test_expired_expiring_and_missing():
    row = tech(lv_switching="2026-11-01", generator_ops="2026-12-15", ups_ops="2027-12-31")
    status = {(g.competence, g.status) for g in training.gaps([row], TODAY)}
    assert ("lv_switching", "EXPIRED") in status
    assert ("generator_ops", "EXPIRING") in status
    assert ("first_aid", "MISSING") in status
    assert not any(c == "ups_ops" for c, _ in status)
