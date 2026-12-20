# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Power maths for a simplified data centre electrical chain.

All formulas assume balanced three-phase loads at 400 V line to line, the
standard low voltage in Germany. This is a learning tool, not a design tool:
real sites use the manufacturer data and a qualified electrical engineer.
"""

# Rubaiya's note: My B.Sc. finally gets to do something useful again. Hello, three-phase power,
# old friend.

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
        """Turn this into a plain dictionary, ready for JSON."""
        return asdict(self)


def ups_path_check(load_kw: float, power_factor: float, ups_kva: float, ups_kw: float) -> UpsCheck:
    """Check one UPS path against the full load.

    A UPS has two ratings, kW and kVA. Whichever is exceeded first is the
    constraint. At a poor power factor the kVA rating usually runs out first,
    which surprises a lot of people (it surprised me).
    """
    if ups_kva <= 0 or ups_kw <= 0:
        raise ValueError("UPS ratings must be positive")
    load_kva = kva_from_kw(load_kw, power_factor)
    kw_pct = 100 * load_kw / ups_kw
    kva_pct = 100 * load_kva / ups_kva
    if abs(kw_pct - kva_pct) < 0.05:
        limit = "kW and kVA (equal)"
    else:
        limit = "kW" if kw_pct > kva_pct else "kVA"
    return UpsCheck(
        load_kw=round(load_kw, 2),
        load_kva=round(load_kva, 2),
        kw_loading_pct=round(kw_pct, 1),
        kva_loading_pct=round(kva_pct, 1),
        limiting_rating=limit,
        survives_single_path_failure=kw_pct <= 100 and kva_pct <= 100,
    )


@dataclass(frozen=True)
class Redundancy:
    """The answer for N, N+1 or 2N: how many modules, and does it survive one failure?"""

    scheme: str
    modules_installed: int
    installed_kw: float
    usable_kw: float
    after_one_failure_kw: float

    def survives_one_failure(self, load_kw: float) -> bool:
        """True when the load is still carried after one module fails."""
        return self.after_one_failure_kw >= load_kw

    def to_dict(self) -> dict:
        """Turn this into a plain dictionary, ready for JSON."""
        return asdict(self)


def redundancy(module_kw: float, needed: int, scheme: str) -> Redundancy:
    """What a redundancy scheme gives you for a load that needs `needed` modules.

    N    : exactly what the load needs. One failure and you are short.
    N+1  : one spare module. One failure and you are still fine.
    2N   : two complete copies (paths A and B). A whole path can fail.
    """
    if needed < 1 or module_kw <= 0:
        raise ValueError("need at least one module with a positive rating")
    scheme = scheme.upper().replace(" ", "")
    if scheme == "N":
        installed = needed
        after = (needed - 1) * module_kw
    elif scheme == "N+1":
        installed = needed + 1
        after = needed * module_kw
    elif scheme == "2N":
        installed = 2 * needed
        after = needed * module_kw  # one whole path is left
    else:
        raise ValueError("scheme must be N, N+1 or 2N")
    return Redundancy(
        scheme=scheme,
        modules_installed=installed,
        installed_kw=installed * module_kw,
        usable_kw=needed * module_kw,
        after_one_failure_kw=after,
    )


def battery_runtime_minutes(
    load_kw: float,
    battery_voltage: float,
    amp_hours: float,
    strings: int = 1,
    inverter_efficiency: float = 0.94,
    usable_fraction: float = 0.8,
) -> float:
    """Very rough UPS battery runtime.

    Ignores the Peukert effect, temperature and ageing, which all make the
    real runtime shorter. Real sites use the manufacturer discharge tables.
    """
    if load_kw <= 0:
        raise ValueError("load must be positive")
    usable_wh = battery_voltage * amp_hours * strings * usable_fraction
    dc_load_w = load_kw * 1000 / inverter_efficiency
    return 60 * usable_wh / dc_load_w


def pue(total_facility_kw: float, it_kw: float) -> float:
    """Power Usage Effectiveness = total facility power / IT power. 1.0 is perfect."""
    if it_kw <= 0:
        raise ValueError("IT load must be positive")
    return total_facility_kw / it_kw


def current_imbalance_pct(currents: list[float]) -> float:
    """Largest deviation from the average phase current, in % of the average."""
    if not currents:
        raise ValueError("need at least one current reading")
    avg = sum(currents) / len(currents)
    if avg == 0:
        return 0.0
    return 100 * max(abs(c - avg) for c in currents) / avg


def _check_pf(power_factor: float) -> None:
    """Stop with a clear error if the power factor is not between 0 and 1."""
    if not 0 < power_factor <= 1:
        raise ValueError("power factor must be between 0 (exclusive) and 1")
