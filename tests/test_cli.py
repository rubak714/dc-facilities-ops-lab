# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""End-to-end tests for the dcops command line."""

# Rubaiya's note: I run the whole tool from here, so nobody has to trust my screenshots.

import json

import pytest

from dcops import __version__
from dcops.cli import main


def run(capsys, *args):
    code = main(["--no-color", *args])
    return code, capsys.readouterr().out


def test_version(capsys):
    with pytest.raises(SystemExit):
        main(["--version"])
    assert __version__ in capsys.readouterr().out


def test_brief(capsys):
    code, out = run(capsys, "brief")
    assert code == 0
    assert "What happened on this shift" in out
    assert "Shift B has nobody valid" in out


def test_scenarios_and_faults(capsys):
    assert "gen-fail" in run(capsys, "scenarios")[1]
    assert "SENSOR_DRIFT" in run(capsys, "faults")[1]


def test_power_fails_when_one_path_cannot_carry_it(capsys):
    code, out = run(capsys, "power", "--load", "34", "--pf", "0.8")
    assert code == 1
    assert "kVA" in out


def test_power_json(capsys):
    code, out = run(capsys, "power", "--json")
    assert json.loads(out)["ups"]["survives_single_path_failure"] is True


def test_cooling_with_vfd(capsys):
    code, out = run(capsys, "cooling", "--vfd-hz", "40")
    assert code == 0 and "affinity" in out
    assert run(capsys, "cooling", "--units", "3")[0] == 1


def test_capacity(capsys):
    code, out = run(capsys, "capacity", "--cooling-units", "5")
    assert "New racks    1" in out
    assert json.loads(run(capsys, "capacity", "--json")[1])["new_racks"] == 0


@pytest.mark.parametrize("scenario", ["calm-day", "gen-fail", "full-day"])
def test_alarms_check_is_perfect(capsys, scenario):
    code, out = run(capsys, "alarms", "--scenario", scenario, "--check", "--advice")
    assert code == 0
    assert "precision 100%, recall 100%" in out


def test_alarms_json(capsys):
    data = json.loads(run(capsys, "alarms", "--json", "--scenario", "crah-trip")[1])
    assert data["score"]["recall"] == 1.0


def test_tickets(capsys):
    out = run(capsys, "tickets", "--scenario", "gen-fail", "--at", "14:15")[1]
    assert "UPS_A_OUTPUT_LOST" in out
    assert "No open tickets" in run(capsys, "tickets", "--scenario", "calm-day")[1]


def test_pm(capsys, tmp_path):
    out = run(capsys, "pm", "-o", str(tmp_path / "pm.csv"))[1]
    assert "OVERDUE" in out and "PM compliance" in out
    assert (tmp_path / "pm.csv").exists()
    assert json.loads(run(capsys, "pm", "--json")[1])[0]["status"] == "OVERDUE"


def test_round_permits_training_cabling(capsys):
    assert run(capsys, "round")[0] == 1
    assert "HOLD" in run(capsys, "permits")[1]
    assert run(capsys, "training")[0] == 1
    assert "FAIL" in run(capsys, "cabling")[1]


def test_safety(capsys):
    assert "generator-run" in run(capsys, "safety")[1]
    out = run(capsys, "safety", "breaker-isolation")[1]
    assert "Freischalten" in out


def test_explain(capsys):
    assert "Do now" in run(capsys, "explain", "crah_trip")[1]
    assert main(["explain", "nope"]) == 2


def test_files(capsys, tmp_path):
    run(capsys, "simulate", "-o", str(tmp_path / "t.csv"))
    run(capsys, "incident", "-o", str(tmp_path / "inc"))
    run(capsys, "rca", "-o", str(tmp_path / "rca"))
    run(capsys, "summary", "-o", str(tmp_path / "sum.md"))
    run(capsys, "dashboard", "-o", str(tmp_path / "site.html"))
    assert len((tmp_path / "t.csv").read_text().splitlines()) == 1441
    assert len(list((tmp_path / "inc").iterdir())) == 3
    assert len(list((tmp_path / "rca").iterdir())) == 3
    assert "Recommended actions" in (tmp_path / "sum.md").read_text()
    assert "<svg" in (tmp_path / "site.html").read_text()


def test_summary_to_stdout_and_quiet_incidents(capsys, tmp_path):
    assert "# Facilities trend summary" in run(capsys, "summary")[1]
    out = run(capsys, "incident", "--scenario", "calm-day", "-o", str(tmp_path))[1]
    assert "No incidents" in out


def test_generator_default_has_time_for_the_tanker(capsys):
    code, out = run(capsys, "generator")
    assert code == 0
    assert "17.7 h" in out
    assert "within 13.7 h" in out


def test_generator_low_tank_fails_and_says_call_now(capsys):
    code, out = run(capsys, "generator", "--fuel", "15")
    assert code == 1
    assert "Call the tanker now" in out


def test_generator_json(capsys):
    code, out = run(capsys, "generator", "--json", "--load", "45")
    data = json.loads(out)
    assert code == 0
    assert data["loading_pct"] == pytest.approx(93.75)
    assert any("headroom" in w for w in data["warnings"])


def test_benchmark_prints_the_noise_cut(capsys):
    code, out = run(capsys, "benchmark", "--seeds", "2")
    assert code == 0
    assert "full-day" in out
    assert "44 % less fan power" in out


def test_benchmark_json_and_markdown(capsys, tmp_path):
    code, out = run(capsys, "benchmark", "--seeds", "1", "--json")
    data = json.loads(out)
    assert code == 0
    assert len(data["results"]) == 6
    assert len(data["drift_minutes"]) == 1
    target = tmp_path / "results.md"
    code, out = run(capsys, "benchmark", "--seeds", "1", "-o", str(target))
    assert code == 0
    assert target.read_text().startswith("# Alarm engine benchmark")
