"""Power maths for a simplified data centre electrical chain.

All formulas assume balanced three-phase loads at 400 V line to line, the
standard low voltage in Germany. This is a learning tool, not a design tool:
real sites use the manufacturer data and a qualified electrical engineer.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass

SQRT3 = math.sqrt(3)
LINE_VOLTAGE_V = 400.0
PHASE_VOLTAGE_V = 230.0
VOLTAGE_TOLERANCE = 0.10  # EN 50160 allows +/- 10 % on the public grid


def kva_from_kw(kw: float, power_factor: float) -> float:
    """Apparent power S (kVA) from real power P (kW): S = P / PF."""
    _check_pf(power_factor)
    return kw / power_factor


def kw_from_kva(kva: float, power_factor: float) -> float:
    """Real power P (kW) from apparent power S (kVA): P = S x PF."""
    _check_pf(power_factor)
    return kva * power_factor


def kvar(kw: float, power_factor: float) -> float:
    """Reactive power Q (kvar). The third side of the power triangle."""
    s = kva_from_kw(kw, power_factor)
    return math.sqrt(max(s * s - kw * kw, 0.0))


def three_phase_current(kva: float, line_voltage: float = LINE_VOLTAGE_V) -> float:
    """Line current in amps for a balanced load: I = S / (sqrt(3) x V_LL)."""
    if line_voltage <= 0:
        raise ValueError("line voltage must be positive")
    return kva * 1000 / (SQRT3 * line_voltage)


def single_phase_current(kva: float, voltage: float = PHASE_VOLTAGE_V) -> float:
    """Current in amps on one phase: I = S / V."""
    if voltage <= 0:
        raise ValueError("voltage must be positive")
    return kva * 1000 / voltage


def voltage_in_tolerance(
    measured: float, nominal: float = LINE_VOLTAGE_V, tolerance: float = VOLTAGE_TOLERANCE
) -> bool:
    """Is a measured voltage inside nominal +/- tolerance?"""
    return abs(measured - nominal) <= nominal * tolerance


@dataclass(frozen=True)
class UpsCheck:
    """Can ONE UPS path carry the whole load? (the 2N failure case)"""

    load_kw: float
    load_kva: float
    kw_loading_pct: float
    kva_loading_pct: float
    limiting_rating: str
    survives_single_path_failure: bool

    def to_dict(self) -> dict:
        return asdict(self)
