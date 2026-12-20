# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the training matrix."""

# Rubaiya's note: Expired training counts as no training. Harsh, but fair.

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


def test_missing_only_counts_for_shift_critical_skills():
    gaps = training.gaps([tech()], TODAY)
    assert {g.competence for g in gaps} == set(training.SHIFT_CRITICAL)


def test_worst_first():
    row = tech(lv_switching="2026-11-01", generator_ops="2026-12-15")
    assert training.gaps([row], TODAY)[0].status == "EXPIRED"


def test_shift_coverage_and_holes():
    full = {c: "2027-12-31" for c in training.SHIFT_CRITICAL}
    matrix = [tech("A", "X", **full), tech("B", "Y", lv_switching="2026-01-01")]
    assert training.shift_coverage(matrix, TODAY)["X"]["lv_switching"] == 1
    holes = training.uncovered(matrix, TODAY)
    assert ("Y", "lv_switching") in holes
    assert not any(shift == "X" for shift, _ in holes)


def test_bundled_matrix_shows_shift_b_gap():
    assert ("B", "lv_switching") in training.uncovered(training.load_matrix(), TODAY)


def test_gap_label():
    (g, *_) = training.gaps([tech(lv_switching="2026-01-01")], TODAY)
    assert g.label == "LV switching (authorised person)"
