# Maintenance and monitoring

## Kinds of maintenance

| Kind | Meaning | Example |
|---|---|---|
| **Preventive (PM)** | On a fixed schedule, before anything fails | Quarterly CRAH filter change |
| **Predictive** | Based on condition measurements | Battery impedance rising, thermal imaging of switchgear |
| **Corrective (CM)** | Fix it after it failed | Replace a tripped fan motor |

A good site does lots of PM and predictive work, so CM stays rare and planned.

## PM compliance

**PM compliance = tasks not overdue ÷ all tasks.** The lab's register has 21 tasks and 4
are overdue, so compliance is 81 %. The number matters less than the story behind it: in
the lab, CRAH-2 was 32 days overdue on the day it tripped, and the BMS sensor calibration
was 30 days overdue on the day a sensor drifted. Two incidents that a calendar could have
prevented.

```bash
dcops pm
```

## The CMMS

A CMMS (computerised maintenance management system) holds the asset register, the PM
schedule, the work orders and their history. The lab's `assets.csv` is a tiny CMMS.

## Rounds and log taking

Once a shift, a technician walks every critical room and writes down readings. Why do it by
hand when there is a BMS? Because a BMS only sees what has a sensor. Your eyes, ears and
nose find the oil drip, the new noise from a bearing, the warm smell from a panel.

## BMS and EPMS

- **BMS** (building management system): cooling, air handling, temperatures, humidity,
  leak detection, often the alarm front end.
- **EPMS** (electrical power monitoring system): breakers, meters, UPS, generators, power
  quality.

## Good alarms

An alarm should be **actionable**, **trusted** and **rare**. Two techniques make that
possible:

- **Persistence (debounce):** the condition must hold for N readings before raising.
- **Hysteresis:** clear at a different value than you raise. Raise above 27 C, clear below
  26 C.

Too many alarms is not "extra safe". It is **alarm fatigue**, and it is how a real alarm
gets ignored.

## Self-check

1. What is the difference between preventive and predictive maintenance?
2. Why walk a round if the BMS already watches the plant?
3. An alarm flaps on and off 40 times an hour. What two settings would you look at?
4. How would you explain PM compliance of 81 % to a manager in one sentence?

> 💬 **Rubaiya's note:** Maintenance is a promise you keep to the night shift.
