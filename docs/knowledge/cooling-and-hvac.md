# Cooling and HVAC

<p align="center"><img src="../assets/hall-cooling.svg" alt="Chiller to CRAH units, cold air through the raised floor into the cold aisle, hot air from the hot aisles back to the CRAHs" width="100%"></p>

## Every watt becomes heat

Almost all of the electrical power used by IT equipment turns into heat. 24 kW of IT plus
2 kW of other losses is 26 kW of heat that must leave the room, every second of the day.

Handy conversions: 1 kW = 3 412 BTU/h, and 1 ton of refrigeration = 3.517 kW.

## Airflow

Air needed: **Q = P / (ρ × c_p × ΔT)**. With ρ = 1.2 kg/m³ and c_p = 1.005 kJ/(kg K):
26 kW at a 12 K temperature rise needs about 1.8 m³/s. A smaller ΔT needs much more air.

## The plant

| Part | What it does |
|---|---|
| **Chiller** | Makes chilled water (about 10 C out, 16 C back in the lab) |
| **CRAH** (computer room air handler) | Blows hall air over a chilled water coil |
| **CRAC** | Like a CRAH, but with its own compressor instead of chilled water |
| **AHU** | Air handling unit, a larger air handler for halls or offices |
| **VFD** (variable frequency drive) | Changes the motor speed by changing the frequency |
| **Exhaust fan** | Removes air, for example hydrogen from a battery room |

## Hot aisle, cold aisle

Server fronts face each other across a **cold aisle**. Their backs face the **hot aisles**.
Blanking panels and closed doors stop hot air from sneaking back to the fronts. A missing
blanking panel is a tiny thing that causes real hot spots.

## ASHRAE inlet range

The ASHRAE TC 9.9 recommended range for server inlet air is **18 to 27 C**. The lab raises
`INLET_TEMP_HIGH` above 27 C (after three readings in a row) and clears it below 26 C.

## Humidity and dew point

Too dry: static electricity. Too wet: condensation, when a surface is colder than the
**dew point**. The lab uses the Magnus formula: 22 C at 45 % RH has a dew point of about
9.5 C.

## VFDs and the fan affinity laws

For a fan: flow ∝ speed, pressure ∝ speed², power ∝ speed³. So a fan at 80 % speed moves
80 % of the air for about **51 % of the power**. That is why almost every modern fan and
pump runs on a VFD.

```bash
dcops cooling --vfd-hz 40
```

## Chilled water

Heat carried by water: P = flow × 4.186 × ΔT (kW, with flow in litres per second). 2 l/s
warming up by 6 K carries about 50 kW. A **low ΔT** usually means the water is moving
without picking up much heat, which wastes pump energy.

## N+1 cooling, and the lesson of CRAH_TRIP

Four 10 kW CRAHs for 26 kW of heat: three can carry it (N = 3), one is spare. On paper.
In the lab, when CRAH-2 trips, the room still overheats near its racks, because capacity in
kW is not the same as cold air in the right place. Containment and airflow matter as much
as the number on the nameplate.

## Self-check

1. A hall has 40 kW of heat. How many tons of cooling is that?
2. A fan VFD goes from 50 Hz to 35 Hz. Roughly how much power does the fan use now?
3. Why can a hall overheat even when the remaining CRAHs have enough kW on paper?
4. Why is a low chilled water ΔT a problem?

> 💬 **Rubaiya's note:** I want to stand in a cold aisle and feel what 22 C supply air actually feels like.
