# Code written by Claude (AI). Idea, direction and review: Rubaiya.
"""Generator fuel: how long can path A run on diesel, and when must the tanker be called?

When the grid drops, the UPS battery buys minutes and the generator buys hours. The
hours depend on two things: how much fuel is in the tank and how hard the engine works.

The fuel burn here uses a straight line, the usual first guess for a diesel set:
a fixed part that the engine burns just to turn over, plus a part for every kW of load.

    litres per hour = 0.06 x rated kW + 0.21 x load kW

For a 48 kW set that gives about 13 l/h at full load and 7.9 l/h at half load, which is
close to typical datasheets. A real site uses the curve from the manufacturer's datasheet.
"""

# Rubaiya's note: First time I learned why a generator needs a tanker call. Cannot wait to hear
# one start onsite.

from __future__ import annotations

from dataclasses import asdict, dataclass

#: Generators are rated at power factor 0.8, so a 60 kVA set gives 48 kW.
GENERATOR_RATED_PF = 0.8
#: Litres per hour per rated kW, burnt even with no load (the engine turning over).
NO_LOAD_L_PER_KW_H = 0.06
#: Extra litres per hour for every kW of load.
LOAD_L_PER_KW_H = 0.21
#: Fuel kept back and never planned for: sludge at the bottom, the pick-up pipe height.
DEFAULT_RESERVE_PCT = 10.0
#: Below this loading a diesel runs too cold and unburnt fuel collects ("wet stacking").
WET_STACKING_PCT = 30.0
#: Above this loading there is little headroom left for a load step.
HIGH_LOADING_PCT = 80.0


def rated_kw(kva: float, power_factor: float = GENERATOR_RATED_PF) -> float:
    """Turn the kVA on the nameplate into kW."""
    if kva <= 0:
        raise ValueError("generator kVA must be positive")
    return kva * power_factor


def fuel_burn_l_per_h(load_kw: float, rated: float) -> float:
    """Diesel burnt per hour at this load (straight line model, see module notes)."""
    if rated <= 0:
        raise ValueError("rated kW must be positive")
    if load_kw < 0:
        raise ValueError("load cannot be negative")
    if load_kw > rated:
        raise ValueError(f"load {load_kw:g} kW is above the rating of {rated:g} kW")
    return NO_LOAD_L_PER_KW_H * rated + LOAD_L_PER_KW_H * load_kw


def runtime_hours(
    tank_l: float,
    fuel_pct: float,
    load_kw: float,
    rated: float,
    reserve_pct: float = DEFAULT_RESERVE_PCT,
) -> float:
    """Hours until the tank reaches the reserve level, at a steady load."""
    if tank_l <= 0:
        raise ValueError("tank size must be positive")
    if not 0 <= fuel_pct <= 100:
        raise ValueError("fuel level must be between 0 and 100 %")
    if not 0 <= reserve_pct < 100:
        raise ValueError("reserve must be between 0 and 100 %")
    usable_l = max(0.0, tank_l * (fuel_pct - reserve_pct) / 100)
    return usable_l / fuel_burn_l_per_h(load_kw, rated)


@dataclass(frozen=True)
class FuelPlan:
    """The generator answer: burn rate, hours left and when to call the tanker."""

    load_kw: float
    rated_kw: float
    loading_pct: float
    burn_l_per_h: float
    usable_l: float
    runtime_h: float
    lead_time_h: float
    call_tanker_within_h: float
    warnings: tuple[str, ...]

    @property
    def tanker_in_time(self) -> bool:
        """True while there is still time to order fuel before the tank runs low."""
        return self.call_tanker_within_h > 0

    def to_dict(self) -> dict:
        """Turn this into a plain dictionary, ready for JSON."""
        data = asdict(self)
        data["warnings"] = list(self.warnings)
        data["tanker_in_time"] = self.tanker_in_time
        return data


def fuel_plan(
    load_kw: float,
    kva: float,
    tank_l: float,
    fuel_pct: float,
    lead_time_h: float,
    reserve_pct: float = DEFAULT_RESERVE_PCT,
) -> FuelPlan:
    """The whole picture for one generator: burn, runtime and when to call the tanker."""
    if lead_time_h < 0:
        raise ValueError("delivery lead time cannot be negative")
    rated = rated_kw(kva)
    burn = fuel_burn_l_per_h(load_kw, rated)
    hours = runtime_hours(tank_l, fuel_pct, load_kw, rated, reserve_pct)
    loading = 100 * load_kw / rated
    warnings: list[str] = []
    if loading < WET_STACKING_PCT:
        warnings.append(
            f"Loading {loading:.0f} % is below {WET_STACKING_PCT:.0f} %: long runs risk wet "
            "stacking. Plan a load bank test."
        )
    if loading > HIGH_LOADING_PCT:
        warnings.append(
            f"Loading {loading:.0f} % is above {HIGH_LOADING_PCT:.0f} %: little headroom "
            "for a load step."
        )
    call_within = hours - lead_time_h
    if call_within <= 0:
        warnings.append("The tank runs low before a delivery can arrive. Call the tanker now.")
    return FuelPlan(
        load_kw=load_kw,
        rated_kw=rated,
        loading_pct=loading,
        burn_l_per_h=burn,
        usable_l=max(0.0, tank_l * (fuel_pct - reserve_pct) / 100),
        runtime_h=hours,
        lead_time_h=lead_time_h,
        call_tanker_within_h=call_within,
        warnings=tuple(warnings),
    )
