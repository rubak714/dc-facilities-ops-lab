# 06 · Cooling and airflow

## The question

How can a room overheat when the remaining cooling units have enough kW on paper?

## What I understand now

Three 10 kW units can carry 26 kW of heat. But cooling is not a number in a spreadsheet,
it is cold air arriving at the front of a server. When CRAH-2 stops, the racks near it get
less cold air, even if the other three units work harder. Containment, blanking panels and
floor tiles decide where the air really goes.

And the VFD surprise: a fan at 80 % speed uses only about half the power. The cube law.

## Where it lives in the code

The `crah-trip` scenario, `cooling.n_plus_1_check()` and `cooling.fan_affinity()`.

## Still learning

How chillers and free cooling work together over a year, and how a real BMS controls
fan speed (PID loops, not only the simple proportional rule in the lab).

> 💬 **Rubaiya's note:** Hot aisle, cold aisle. Keep them apart, like cats and cucumbers.
