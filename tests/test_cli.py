"""End-to-end tests for the dcops command line."""

import json

import pytest

from dcops import __version__
from dcops.cli import main


def run(capsys, *args):
    code = main(["--no-color", *args])
    return code, capsys.readouterr().out
