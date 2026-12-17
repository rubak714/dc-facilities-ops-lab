"""Root cause analysis, led like a meeting and not like a blame game.

For each fault there are five whys, a fishbone (Ishikawa) diagram, the subject
matter experts (SMEs) who should be in the room, and mitigation actions with
an owner. The output is a Markdown pack the lead technician brings to the
RCA meeting, so the hour is spent on decisions and not on finding the data.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from dcops import faults
from dcops.incidents import Incident


@dataclass(frozen=True)
class RcaKit:
    five_whys: tuple[str, ...]
    fishbone: dict[str, tuple[str, ...]]  # category -> causes
    smes: tuple[str, ...]
    mitigations: tuple[tuple[str, str], ...]  # (action, owner)
