# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for copper and fibre checks."""

# Rubaiya's note: A failing cable test here costs nothing. On site it costs an afternoon.

import pytest

from dcops import cabling


def test_copper_inside_limits():
    assert cabling.copper_ok(90, 10) == (True, "channel 100 m")


def test_copper_permanent_link_too_long():
    ok, why = cabling.copper_ok(91, 2)
    assert not ok and "90 m" in why


def test_copper_channel_too_long():
    ok, why = cabling.copper_ok(88, 13)
    assert not ok and "100 m" in why


def test_copper_negative_length():
    with pytest.raises(ValueError):
        cabling.copper_ok(-1, 2)


def test_fibre_budget_short_multimode_link():
    # 0.1 km x 3.5 dB/km + 2 x 0.75 dB = 1.85 dB
    assert cabling.fibre_loss_budget(100, "OM4@850", 2) == pytest.approx(1.85)


def test_fibre_budget_with_splices():
    assert cabling.fibre_loss_budget(1000, "OS2@1310", 2, 2) == pytest.approx(3.1)


def test_unknown_fibre():
    with pytest.raises(KeyError):
        cabling.fibre_loss_budget(100, "OM9@999")
    with pytest.raises(ValueError):
        cabling.fibre_loss_budget(-5)


def test_bundled_results():
    results = {r.cable_id: r.verdict for r in cabling.check_tests(cabling.load_tests())}
    assert results["CU-BMS-001"] == "PASS"
    assert results["CU-CCTV-014"] == "FAIL"
    assert results["CU-EPMS-007"] == "FAIL"  # split pair
    assert results["FO-HALL1-A02"] == "FAIL"
    assert results["FO-CAMPUS-01"] == "PASS"
