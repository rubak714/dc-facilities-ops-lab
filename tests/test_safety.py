"""Tests for the safety gate. Nobody starts work until every box is ticked."""

import pytest

from dcops import safety
from dcops.safety import SafetyGate, SafetyGateError
