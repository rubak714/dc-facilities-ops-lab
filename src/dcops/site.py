# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""The simulated site: one data hall, fed by two power paths and cooled N+1.

Every other module takes its numbers from here, so a change to the site is a
change in one place. The numbers are small on purpose (a lab, not a campus),
which keeps the maths easy to check by hand.
"""

# Rubaiya's note: One small hall, numbers I can check by hand. A real site will be bigger, and I
# am ready to learn it.

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Site:
    """The numbers of the simulated site: power, cooling and racks."""

    name: str = "LAB-HALL-1 (simulated)"
    # electrical: 2N, two complete paths A and B
    line_voltage_v: float = 400.0
    power_factor: float = 0.9
    ups_kva: float = 40.0  # per path
    ups_kw: float = 36.0  # per path
    battery_voltage_v: float = 480.0
    battery_amp_hours: float = 7.0
    generator_kva: float = 60.0  # per path
    generator_tank_l: float = 200.0  # day tank per generator
    fuel_lead_time_h: float = 4.0  # contract time for an emergency delivery
    # cooling: N+1
    crah_units: tuple[str, ...] = ("CRAH-1", "CRAH-2", "CRAH-3", "CRAH-4")
    crah_unit_kw: float = 10.0
    crah_needed: int = 3
    # IT
    racks: int = 9
    base_it_kw: float = 24.0
    other_heat_kw: float = 2.0
    supply_air_offset_c: float = 4.0  # supply air is about 4 C below server inlet
    notes: list[str] = field(
        default_factory=lambda: [
            "Example values for learning. Real sites use their own design documents.",
        ]
    )

    @property
    def crah_installed(self) -> int:
        """How many cooling units are installed."""
        return len(self.crah_units)

    @property
    def paths(self) -> tuple[str, str]:
        """The two power paths, A and B."""
        return ("A", "B")


DEFAULT_SITE = Site()
