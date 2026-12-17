# INC-20261201-04 Utility loss on path A and the generator fails to start (simulated)

> [!NOTE]
> Written by `dcops incident` from scenario `gen-fail` (seed 7). Training data only, no real site.

| | |
|---|---|
| **Asset** | GEN-A |
| **Severity** | CRITICAL |
| **Window** | 2026-12-01, 14:00 to 14:20 |
| **Procedure** | [EOP-001-utility-power-loss.md](../procedures/EOP-001-utility-power-loss.md) |

## What happened

The grid drops on path A and GEN-A does not start. UPS-A runs on battery until it is flat, about eleven minutes later, then drops its output. Path B carries the whole IT load on its own. Nothing goes dark, because the site is 2N, but for those minutes one more fault would have taken the hall down.

## Timeline

| Time | Event | Alarm | Severity |
|---|---|---|---|
| 14:00 | RAISE | `UTILITY_A_LOST` | CRITICAL |
| 14:00 | RAISE | `UPS_A_ON_BATTERY` | CRITICAL |
| 14:01 | RAISE | `GEN_A_FAIL_TO_START` | CRITICAL |
| 14:08 | RAISE | `UPS_A_BATTERY_LOW` | CRITICAL |
| 14:11 | CLEAR | `UPS_A_ON_BATTERY` | CRITICAL |
| 14:11 | RAISE | `UPS_A_OUTPUT_LOST` | CRITICAL |
| 14:20 | CLEAR | `UTILITY_A_LOST` | CRITICAL |
| 14:20 | CLEAR | `GEN_A_FAIL_TO_START` | CRITICAL |
| 14:20 | CLEAR | `UPS_A_OUTPUT_LOST` | CRITICAL |
| 15:19 | CLEAR | `UPS_A_BATTERY_LOW` | CRITICAL |

```mermaid
timeline
    title GEN-A, Utility loss on path A and the generator fails to start
    14.00 : UTILITY_A_LOST raised : UPS_A_ON_BATTERY raised
    14.01 : GEN_A_FAIL_TO_START raised
    14.08 : UPS_A_BATTERY_LOW raised
    14.11 : UPS_A_ON_BATTERY cleared : UPS_A_OUTPUT_LOST raised
    14.20 : UTILITY_A_LOST cleared : GEN_A_FAIL_TO_START cleared : UPS_A_OUTPUT_LOST cleared
    15.19 : UPS_A_BATTERY_LOW cleared
```

## Facts (from the data)

- Grid supply on path A was lost for 20 minutes.
- UPS-A ran on battery for 11 minute(s), lowest charge 0 %.
- GEN-A never started.
- UPS-A dropped its output for 9 minutes; UPS-B carried up to 27.4 kW alone (76 % of its rating).
- The IT load stayed powered the whole time.
- PM register: GEN-A 'Annual load bank test' was 11 days overdue on this day.

## Possible causes (not confirmed)

- Weak or failed starter battery
- Fuel problem (empty day tank, blocked filter, air in the line)
- Generator left in manual or off mode after maintenance
- Control or start signal fault

## Missing evidence

- [ ] Generator controller alarm and mode at the time of the start request
- [ ] Starter battery voltage and age
- [ ] Fuel level in the day tank
- [ ] Date and result of the last generator test run

## Immediate actions

1. Escalate at once: this is a loss of redundancy on the power side
2. Confirm path B is healthy and below its rating
3. Try a start only per EOP-001 and only if authorised
4. Stop all planned work on path B

## Prevention

- Never skip the monthly generator run
- Check the starter battery on every walkthrough round
- Lock the generator in AUTO after maintenance, with a second person checking

## Safety

Any hands-on work for this incident starts with `dcops safety generator-run`. Nobody opens a panel because an alarm is red.
