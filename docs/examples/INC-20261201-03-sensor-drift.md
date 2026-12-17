# INC-20261201-03 Supply air sensor drift (simulated)

> [!NOTE]
> Written by `dcops incident` from scenario `full-day` (seed 7). Training data only, no real site.

| | |
|---|---|
| **Asset** | BMS-1 |
| **Severity** | MINOR |
| **Window** | 2026-12-01, 18:00 to 23:59 |
| **Procedure** | [SOP-001-daily-walkthrough.md](../procedures/SOP-001-daily-walkthrough.md) |

## What happened

A supply air temperature sensor slowly starts to read higher and higher. The servers say the room is fine. Nothing is wrong with the cooling, but if someone trusted the sensor they might start changing setpoints for no reason.

## Timeline

| Time | Event | Alarm | Severity |
|---|---|---|---|
| 19:56 | RAISE | `SENSOR_DISAGREEMENT` | MINOR |

```mermaid
timeline
    title BMS-1, Supply air sensor drift
    19.56 : SENSOR_DISAGREEMENT raised
```

## Facts (from the data)

- The supply air sensor drifted up to 7.2 C away from what the inlet readings predict.
- Inlet temperature stayed between 21.9 and 23.0 C, so the room itself was fine.
- PM register: BMS-1 'Semi-annual sensor calibration check' was 30 days overdue on this day.

## Possible causes (not confirmed)

- Sensor ageing or calibration drift
- Loose or corroded wiring
- Sensor moved, or something warm placed near it

## Missing evidence

- [ ] A reading from a calibrated handheld at the same spot
- [ ] Date of the last BMS calibration

## Immediate actions

1. Do not change any setpoint based on this sensor alone
2. Measure with a calibrated handheld and compare
3. Raise a ticket to recalibrate or replace the sensor

## Prevention

- Keep the semi-annual BMS calibration check on time
- Alarm when two sensors that should agree do not

## Safety

Any hands-on work for this incident starts with `dcops safety sensor-check`. Nobody opens a panel because an alarm is red.
