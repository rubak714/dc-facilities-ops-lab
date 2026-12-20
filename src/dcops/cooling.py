# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Cooling maths for a simplified data hall.

The big idea: almost every watt the IT equipment uses turns into heat, and
the cooling plant has to carry that heat away, all day, every day.
"""

# Rubaiya's note: The cube law surprised me: 80 % speed for about half the power. Physics is
# generous.

from __future__ import annotations

import math
from dataclasses import asdict, dataclass

AIR_DENSITY = 1.2  # kg/m3 at about 20 C
AIR_CP = 1.005  # kJ/(kg K)
KW_TO_BTU_H = 3412.14
KW_PER_TON = 3.517  # 1 ton of refrigeration = 3.517 kW
M3S_TO_CFM = 2118.88

# ASHRAE TC 9.9 recommended server inlet range (classes A1 to A4)
INLET_MIN_C = 18.0
INLET_MAX_C = 27.0


def heat_load_kw(it_kw: float, other_losses_kw: float = 0.0) -> float:
    """Heat in the room: IT power plus other losses (lights, UPS losses, people)."""
    return it_kw + other_losses_kw


def kw_to_btu_h(kw: float) -> float:
    """Convert kW of heat to BTU per hour (used on many datasheets)."""
    return kw * KW_TO_BTU_H


def kw_to_tons(kw: float) -> float:
    """Convert kW of heat to tons of refrigeration."""
    return kw / KW_PER_TON


def required_airflow_m3s(heat_kw: float, delta_t_k: float) -> float:
    """Airflow needed to carry the heat away: Q = P / (rho x cp x dT)."""
    if delta_t_k <= 0:
        raise ValueError("delta T must be positive")
    return heat_kw / (AIR_DENSITY * AIR_CP * delta_t_k)


def m3s_to_cfm(m3s: float) -> float:
    """Cubic metres per second to cubic feet per minute (US datasheets love CFM)."""
    return m3s * M3S_TO_CFM


@dataclass(frozen=True)
class CoolingCheck:
    """The cooling answer: heat load, units needed and whether a spare is left."""

    heat_kw: float
    installed_kw: float
    capacity_after_one_failure_kw: float
    headroom_after_failure_kw: float
    survives_one_unit_failure: bool

    def to_dict(self) -> dict:
        """Turn this into a plain dictionary, ready for JSON."""
        return asdict(self)


def n_plus_1_check(heat_kw: float, unit_kw: float, units: int) -> CoolingCheck:
    """Can the room stay cool if one cooling unit fails?"""
    if units < 1:
        raise ValueError("need at least one cooling unit")
    total = unit_kw * units
    after = unit_kw * (units - 1)
    return CoolingCheck(
        heat_kw=round(heat_kw, 2),
        installed_kw=total,
        capacity_after_one_failure_kw=after,
        headroom_after_failure_kw=round(after - heat_kw, 2),
        survives_one_unit_failure=after >= heat_kw,
    )


def units_needed(heat_kw: float, unit_kw: float) -> int:
    """N: the smallest number of units that can carry the heat on their own."""
    if unit_kw <= 0:
        raise ValueError("unit capacity must be positive")
    return max(1, math.ceil(heat_kw / unit_kw))


def inlet_status(temp_c: float) -> str:
    """LOW, OK or HIGH against the ASHRAE recommended inlet range."""
    if temp_c < INLET_MIN_C:
        return "LOW"
    if temp_c > INLET_MAX_C:
        return "HIGH"
    return "OK"


def dew_point_c(temp_c: float, rh_pct: float) -> float:
    """Dew point with the Magnus formula. Below it, water condenses on things."""
    if not 0 < rh_pct <= 100:
        raise ValueError("relative humidity must be between 0 and 100")
    a, b = 17.62, 243.12
    gamma = math.log(rh_pct / 100) + a * temp_c / (b + temp_c)
    return b * gamma / (a - gamma)


def chilled_water_delta_t(entering_c: float, leaving_c: float) -> float:
    """How much the chilled water warms up across the load. Low delta T wastes pumping."""
    return entering_c - leaving_c


def chiller_load_kw(flow_l_s: float, delta_t_k: float) -> float:
    """Heat taken away by chilled water: P = flow x 4.186 kJ/(kg K) x dT (1 l is about 1 kg)."""
    if flow_l_s < 0:
        raise ValueError("flow cannot be negative")
    return flow_l_s * 4.186 * delta_t_k


def fan_affinity(speed_ratio: float) -> dict[str, float]:
    """Fan affinity laws: flow ~ speed, pressure ~ speed squared, power ~ speed cubed.

    This is why variable frequency drives (VFDs) save so much energy: a fan at
    80 % speed moves 80 % of the air for only about half the power.
    """
    if speed_ratio < 0:
        raise ValueError("speed ratio cannot be negative")
    return {
        "flow": speed_ratio,
        "pressure": speed_ratio**2,
        "power": speed_ratio**3,
    }


def spread_fan_power(units_needed: int, units_running: int) -> dict[str, float]:
    """Share the airflow over more fans at lower speed, and compare the fan power.

    Three CRAHs at 100 % move the same air as four at 75 %. By the cube law each of the
    four uses 0.75 cubed = 42 % power, so together 1.69 units instead of 3: about 44 %
    less fan power, and the spare unit is already running if one trips. Real fans have a
    minimum speed and some motor and drive losses, so the real saving is a bit smaller.
    """
    if units_needed < 1:
        raise ValueError("need at least one unit")
    if units_running < units_needed:
        raise ValueError("cannot move the needed air with fewer units than needed")
    speed = units_needed / units_running
    power = units_running * fan_affinity(speed)["power"] / units_needed
    return {"speed": speed, "power_ratio": power, "saving_pct": 100 * (1 - power)}


def vfd_speed_ratio(frequency_hz: float, base_hz: float = 50.0) -> float:
    """Motor speed as a fraction of base speed, from the VFD output frequency."""
    if base_hz <= 0:
        raise ValueError("base frequency must be positive")
    return frequency_hz / base_hz
