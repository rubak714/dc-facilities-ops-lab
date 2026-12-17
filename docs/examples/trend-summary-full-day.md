# Facilities trend summary

**Period:** 2026-12-01 (24 h simulated, scenario `full-day`, seed 7)  
**Site:** LAB-HALL-1 (simulated), training data only

## Key numbers

| Metric | Value |
|---|---|
| IT power availability | 100.000 % |
| Average / peak IT load | 24.0 kW / 27.8 kW |
| Alarms raised (critical / major / minor) | 2 / 3 / 1 |
| Minutes with cooling redundancy lost | 90 |
| Minutes with inlet above 27 C | 40 |
| Minutes UPS-A on battery | 1 |
| Minutes path A on generator | 24 |
| Minutes UPS-A output lost | 0 |
| PM compliance (tasks not overdue) | 81.0 % |
| PM overdue / due in 14 days | 4 / 3 |
| Walkthrough findings | 4 |

## Recommended actions

1. Cooling ran at N for 90 min and the inlet was above 27 C for 40 min with 3 of 4 units running. Check airflow and containment: 3 units are enough on paper but were not enough in the aisle.
2. Path A ran on the generator for 24 min. Get the grid fault report, check the battery recharge, and top up the fuel (2.1 % used).
3. The supply air sensor drifted. Check it with a calibrated handheld and schedule a recalibration (the BMS-1 calibration PM is linked).
4. PM overdue: GEN-A Annual load bank test (11 days). Plan it with a MOP this week.
5. PM overdue: BAT-A Quarterly battery impedance test (8 days). Plan it with a MOP this week.
6. PM overdue: CRAH-2 Quarterly filter change and belt check (32 days). Plan it with a MOP this week.
7. PM overdue: BMS-1 Semi-annual sensor calibration check (30 days). Plan it with a MOP this week.
8. Round finding: UPS-B Battery temperature = 29.5 C (limit 15 to 27). Every 10 C above 25 C roughly halves battery life.
9. Round finding: VFD-AHU-1 Heatsink temperature = 74 C (limit 0 to 70). A hot heatsink usually means dust or a failed drive fan.
10. Round finding: GEN-B Starter battery voltage = 23.4 V (limit 24 to 28.8). A weak starter battery means a failed start.
11. Round finding: SWG-LV-A Phase current imbalance = 17.1 % (limit <= 10 %). Unbalanced phases heat up cables and breakers. Check how the load is spread.

## Alarm log

| Time | Event | Alarm | Severity |
|---|---|---|---|
| 06:00 | RAISE | `COOLING_REDUNDANCY_LOST` | MAJOR |
| 07:10 | RAISE | `INLET_TEMP_HIGH` | MAJOR |
| 07:30 | CLEAR | `COOLING_REDUNDANCY_LOST` | MAJOR |
| 07:55 | CLEAR | `INLET_TEMP_HIGH` | MAJOR |
| 14:00 | RAISE | `UTILITY_A_LOST` | CRITICAL |
| 14:00 | RAISE | `UPS_A_ON_BATTERY` | CRITICAL |
| 14:01 | CLEAR | `UPS_A_ON_BATTERY` | CRITICAL |
| 14:01 | RAISE | `GEN_A_ON_LOAD` | MAJOR |
| 14:20 | CLEAR | `UTILITY_A_LOST` | CRITICAL |
| 14:25 | CLEAR | `GEN_A_ON_LOAD` | MAJOR |
| 19:56 | RAISE | `SENSOR_DISAGREEMENT` | MINOR |
