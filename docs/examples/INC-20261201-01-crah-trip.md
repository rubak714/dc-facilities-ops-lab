# INC-20261201-01 Cooling unit trip and high inlet temperature (simulated)

> [!NOTE]
> Written by `dcops incident` from scenario `full-day` (seed 7). Training data only, no real site.

| | |
|---|---|
| **Asset** | CRAH-2 |
| **Severity** | MAJOR |
| **Window** | 2026-12-01, 06:00 to 07:30 |
| **Procedure** | [EOP-002-cooling-unit-failure.md](../procedures/EOP-002-cooling-unit-failure.md) |

## What happened

One of four cooling units stops. On paper three units are enough, so the hall is now at N with no spare. In practice the racks near the failed unit get warm, and the inlet temperature climbs past 27 C about an hour later.

## Timeline

| Time | Event | Alarm | Severity |
|---|---|---|---|
| 06:00 | RAISE | `COOLING_REDUNDANCY_LOST` | MAJOR |
| 07:10 | RAISE | `INLET_TEMP_HIGH` | MAJOR |
| 07:30 | CLEAR | `COOLING_REDUNDANCY_LOST` | MAJOR |
| 07:55 | CLEAR | `INLET_TEMP_HIGH` | MAJOR |

```mermaid
timeline
    title CRAH-2, Cooling unit trip and high inlet temperature
    06.00 : COOLING_REDUNDANCY_LOST raised
    07.10 : INLET_TEMP_HIGH raised
    07.30 : COOLING_REDUNDANCY_LOST cleared
    07.55 : INLET_TEMP_HIGH cleared
```

## Facts (from the data)

- Running cooling units dropped from 4 to 3.
- Inlet temperature peaked at 28.6 C at 07:28.
- Inlet was above 27 C for 40 minutes.
- Remaining fans reached 100 % speed.
- The redundancy alarm came 70 minutes before the temperature alarm.
- PM register: CRAH-2 'Quarterly filter change and belt check' was 32 days overdue on this day.

## Possible causes (not confirmed)

- Worn belt or blocked filter (check the PM register first)
- Fan motor or controller fault
- Loss of power to the unit
- Chilled water supply problem (valve, pump, chiller)

## Missing evidence

- [ ] Unit fault code and controller log
- [ ] Power status of the unit at its local isolator
- [ ] Chilled water supply and return temperatures
- [ ] Whether 3 units really carry the heat: capacity on paper is not airflow in the aisle

## Immediate actions

1. Tell the shift lead as soon as redundancy is lost, not when it gets hot
2. Check the unit locally: alarms, isolator, filters, belt
3. Watch inlet temperatures near the failed unit closely
4. Call the vendor with the fault code if it does not restart cleanly

## Prevention

- Close the overdue CRAH-2 PM and review why it slipped
- Alarm on lost redundancy, not only on temperature
- Check containment and blanking panels near CRAH-2

## Safety

Any hands-on work for this incident starts with `dcops safety crah-filter-change`. Nobody opens a panel because an alarm is red.
