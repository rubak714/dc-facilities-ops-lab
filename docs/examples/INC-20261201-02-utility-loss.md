# INC-20261201-02 Utility power loss on path A, generator takes the load (simulated)

> [!NOTE]
> Written by `dcops incident` from scenario `full-day` (seed 7). Training data only, no real site.

| | |
|---|---|
| **Asset** | UTILITY-A |
| **Severity** | CRITICAL |
| **Window** | 2026-12-01, 14:00 to 14:20 |
| **Procedure** | [EOP-001-utility-power-loss.md](../procedures/EOP-001-utility-power-loss.md) |

## What happened

The grid supply to path A drops. UPS-A carries the load on battery for a moment, generator GEN-A starts, and the ATS moves path A onto the generator. Twenty minutes later the grid is back, the ATS waits five minutes for a stable supply, then transfers back. The IT load never notices. This is the design working.

## Timeline

| Time | Event | Alarm | Severity |
|---|---|---|---|
| 14:00 | RAISE | `UTILITY_A_LOST` | CRITICAL |
| 14:00 | RAISE | `UPS_A_ON_BATTERY` | CRITICAL |
| 14:01 | CLEAR | `UPS_A_ON_BATTERY` | CRITICAL |
| 14:01 | RAISE | `GEN_A_ON_LOAD` | MAJOR |
| 14:20 | CLEAR | `UTILITY_A_LOST` | CRITICAL |
| 14:25 | CLEAR | `GEN_A_ON_LOAD` | MAJOR |

```mermaid
timeline
    title UTILITY-A, Utility power loss on path A, generator takes the load
    14.00 : UTILITY_A_LOST raised : UPS_A_ON_BATTERY raised
    14.01 : UPS_A_ON_BATTERY cleared : GEN_A_ON_LOAD raised
    14.20 : UTILITY_A_LOST cleared
    14.25 : GEN_A_ON_LOAD cleared
```

## Facts (from the data)

- Grid supply on path A was lost for 20 minutes.
- UPS-A ran on battery for 1 minute(s), lowest charge 91 %.
- Path A ran on GEN-A for 24 minutes and used 2.1 % fuel.
- The IT load stayed powered the whole time.
- PM register: GEN-A 'Annual load bank test' was 11 days overdue on this day.

## Possible causes (not confirmed)

- Fault on the grid operator side
- Upstream breaker or transformer trip on site
- Protection relay operation

## Missing evidence

- [ ] Grid operator fault report
- [ ] Protection relay and breaker logs
- [ ] Generator start time and ATS transfer time from the controllers

## Immediate actions

1. Confirm the generator started and the ATS transferred
2. Confirm path B is healthy
3. Watch fuel level, generator alarms and battery recharge
4. Follow EOP-001 and keep a timeline

## Prevention

- Keep the monthly generator run and annual load bank test on time
- Top up fuel after every run
- Review the retransfer delay with the electrical team

## Safety

Any hands-on work for this incident starts with `dcops safety generator-run`. Nobody opens a panel because an alarm is red.
