# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for the preventive maintenance tracker."""

# Rubaiya's note: Overdue is a status, not a feeling. These tests keep it that way.

from datetime import date

import pytest

from dcops import pm

TODAY = date(2026, 12, 1)


@pytest.fixture(scope="module")
def statuses():
    return pm.pm_status(pm.load_register(), TODAY)


def test_bundled_register_loads():
    tasks = pm.load_register()
    assert len(tasks) >= 16
    assert all(t.interval_days > 0 for t in tasks)


def test_due_date():
    task = pm.load_register()[0]
    assert task.due_date() > task.last_done


def test_overdue_items(statuses):
    overdue = {s.task.asset_id for s in statuses if s.status == "OVERDUE"}
    assert {"CRAH-2", "BMS-1", "GEN-A"} <= overdue


def test_worst_first(statuses):
    assert statuses[0].status == "OVERDUE"
    order = [pm.STATUS_ORDER[s.status] for s in statuses]
    assert order == sorted(order)


def test_due_soon_window():
    task = pm.PmTask("X-1", "Thing", "Here", "Check", 30, date(2026, 11, 10), "Low")
    assert pm.pm_status([task], TODAY)[0].status == "DUE_SOON"
    assert pm.pm_status([task], TODAY, due_soon_days=5)[0].status == "OK"


def test_days_overdue(statuses):
    crah = next(s for s in statuses if s.task.asset_id == "CRAH-2")
    assert crah.days_overdue == 32
    assert crah.days_left == -32


def test_compliance(statuses):
    assert pm.compliance_pct([]) == 100.0
    assert 0 < pm.compliance_pct(statuses) < 100


def test_overdue_for_one_asset(statuses):
    assert [s.task.pm_task for s in pm.overdue_for(statuses, "CRAH-2")] == [
        "Quarterly filter change and belt check"
    ]
    assert pm.overdue_for(statuses, "CRAH-1") == []


def test_write_and_reload_schedule(tmp_path, statuses):
    path = pm.write_schedule(statuses, tmp_path / "pm.csv")
    text = path.read_text()
    assert text.startswith("status,asset_id")
    assert "OVERDUE,CRAH-2" in text


def test_load_register_from_a_file(tmp_path):
    p = tmp_path / "assets.csv"
    p.write_text(
        "asset_id,type,location,pm_task,interval_days,last_done,criticality\n"
        "UPS-Z,UPS,Room Z,Check,90,2026-01-01,High\n"
    )
    (task,) = pm.load_register(p)
    assert task.asset_id == "UPS-Z"
    assert pm.pm_status([task], TODAY)[0].status == "OVERDUE"
