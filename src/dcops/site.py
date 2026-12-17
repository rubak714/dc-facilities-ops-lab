"""The simulated site: one data hall, fed by two power paths and cooled N+1.

Every other module takes its numbers from here, so a change to the site is a
change in one place. The numbers are small on purpose (a lab, not a campus),
which keeps the maths easy to check by hand.
"""

from __future__ import annotations

from dataclasses import dataclass, field
