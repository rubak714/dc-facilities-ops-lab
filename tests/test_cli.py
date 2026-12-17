"""End-to-end tests for the dcops command line."""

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
