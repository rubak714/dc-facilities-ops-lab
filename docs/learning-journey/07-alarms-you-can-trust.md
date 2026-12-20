# 07 · Alarms you can trust

## The question

Why would anyone ignore an alarm?

## What I understand now

Because it cried wolf. An alarm that flaps on and off forty times an hour teaches people
to stop looking. Two simple ideas fix most of it:

- **Persistence:** three hot readings in a row before raising.
- **Hysteresis:** raise above 27 C, clear only below 26 C.

The other lesson: the **first** alarm is often the important one.
`COOLING_REDUNDANCY_LOST` came 70 minutes before `INLET_TEMP_HIGH`. Acting on the first
alarm is how the second one never comes.

## Where it lives in the code

`alarms.py`, and `test_without_hysteresis_the_alarm_would_flap`, which proves the point by
turning hysteresis off.

> 💬 **Rubaiya's note:** An alarm that cries wolf gets ignored. I want my alarms to be believed.
