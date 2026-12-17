# MOP-001 Generator GEN-A monthly no-load run

> Training document written for this project to practise the MOP format.
> Real steps come from the manufacturer manual and the site's approved MOP.
> Only authorised staff carry out this work.

| Field | Value |
|---|---|
| Asset | GEN-A, diesel generator, path A |
| PM task | Monthly no-load run and visual inspection (see the [asset register](../../src/dcops/data/assets.csv)) |
| Customer risk | Low. Path A stays on the grid. Path B is not touched. |
| Roles | Performer (authorised technician), Verifier (second technician), Approver (shift lead) |
| Duration | About 60 minutes |
| Safety checklist | `dcops safety generator-run` |

## Risk assessment

| Hazard | Control |
|---|---|
| Rotating parts, hot exhaust | Guards in place, stay out of marked zones while it runs |
| Noise | Hearing protection in the generator room |
| Fuel leak or fire | Check for leaks before start, extinguisher present, no hot work nearby |
| Grid fails during the test | The ATS stays in AUTO, so it can still transfer. Follow EOP-001. |
| Generator left out of AUTO after the test | Hold point at the end: the Verifier confirms AUTO |

## Before you start (all must be true)

- [ ] Change approved, BMS team told that generator alarms are expected
- [ ] Path B healthy, no active critical alarms on site
- [ ] No other work on path A, and none on path B either
- [ ] Fuel at least 75 %, starter battery voltage normal
