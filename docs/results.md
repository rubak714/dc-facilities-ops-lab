# Alarm engine benchmark

Seeds 1 to 200 for every scenario, one simulated day per seed.
Made with `dcops benchmark -o docs/results.md`.

| Scenario | Should fire | Engine alarms | Naive alarms | Noise cut | Missed |
|---|---:|---:|---:|---:|---:|
| calm-day | 0 | 0 | 0 | 0.0 % | 0 |
| crah-trip | 400 | 400 | 774 | 48.3 % | 0 |
| utility-loss | 600 | 600 | 600 | 0.0 % | 0 |
| gen-fail | 1000 | 1000 | 1000 | 0.0 % | 0 |
| sensor-drift | 200 | 200 | 676 | 70.4 % | 0 |
| full-day | 1200 | 1200 | 2050 | 41.5 % | 0 |

Sensor drift found after 108 to 126 minutes, 114 on average.

**Naive** means the same thresholds with no persistence and no hysteresis: raise on
the first bad minute, clear on the first good one. The extra naive alarms are the
same alarm flapping on and off around its threshold.

**What this shows:** persistence and hysteresis cut repeat alarms without hiding a
single fault in these scenarios. **What it does not show:** the simulator and the
rules were written for the same lab, so zero missed faults is a check that they
agree, not proof that the rules would work on a real site.
