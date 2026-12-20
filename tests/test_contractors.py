# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Tests for contractor permit checks."""

# Rubaiya's note: A permit with a missing escort must say HOLD. No exceptions, not even for nice
# people.

from datetime import datetime

from dcops import contractors
from dcops.contractors import Permit


def permit(pid="P1", asset="CRAH-1", path="", start=8, end=10, **flags):
    defaults = {"mop_approved": True, "rams_received": True, "induction_done": True}
    defaults.update(flags)
    return Permit(
        permit_id=pid,
        contractor="Example (fictional)",
        task="Test",
        asset_id=asset,
        path=path,
        start=datetime(2026, 12, 1, start),
        end=datetime(2026, 12, 1, end),
        escort=flags.pop("escort", "A. Person"),
        **{k: defaults[k] for k in ("mop_approved", "rams_received", "induction_done")},
    )


def test_clean_permit_is_ready():
    p = [permit()]
    assert contractors.ready_to_start(p, contractors.check_permits(p)) == ["P1"]


def test_missing_paperwork_blocks():
    p = [permit(mop_approved=False, rams_received=False, induction_done=False)]
    issues = contractors.check_permits(p)
    assert len([i for i in issues if i.blocking]) == 3
    assert contractors.ready_to_start(p, issues) == []


def test_critical_plant_needs_an_escort():
    p = [permit(asset="UPS-A", escort="")]
    assert any("escort" in i.problem and i.blocking for i in contractors.check_permits(p))


def test_low_risk_without_escort_is_only_a_note():
    p = [permit(asset="CRAH-1", escort="")]
    issues = contractors.check_permits(p)
    assert issues and not any(i.blocking for i in issues)


def test_never_a_and_b_at_the_same_time():
    p = [permit("PA", "UPS-A", "A", 8, 12), permit("PB", "UPS-B", "B", 11, 13)]
    issues = contractors.check_permits(p)
    assert any("never A and B" in i.problem for i in issues)


def test_a_then_b_is_fine():
    p = [permit("PA", "UPS-A", "A", 8, 10), permit("PB", "UPS-B", "B", 10, 12)]
    assert not any("never A and B" in i.problem for i in contractors.check_permits(p))


def test_permit_that_ends_before_it_starts():
    assert any(
        "Ends before" in i.problem for i in contractors.check_permits([permit(start=10, end=9)])
    )


def test_bundled_permits():
    permits = contractors.load_permits()
    issues = contractors.check_permits(permits)
    assert contractors.ready_to_start(permits, issues) == ["PTW-0102"]
    assert all("fictional" in p.contractor for p in permits)


def test_load_from_file(tmp_path):
    f = tmp_path / "p.csv"
    f.write_text(
        "permit_id,contractor,task,asset_id,path,start,end,mop_approved,rams_received,"
        "induction_done,escort\nX,Y,Z,GEN-A,a,2026-12-01T08:00,2026-12-01T09:00,Yes,y,1,Me\n"
    )
    (p,) = contractors.load_permits(f)
    assert p.path == "A" and p.critical and p.mop_approved
