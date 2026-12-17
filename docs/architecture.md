# How the lab is built

The lab is a small Python package called `dcops` with no runtime dependencies. One idea
runs through all of it: **the simulator knows the truth, the alarm engine does not.** The
simulator breaks things on purpose and remembers what it broke. The alarm engine only sees
the readings, like a real BMS. That is why "precision 100 %, recall 100 %" means something.
