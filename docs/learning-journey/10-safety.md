# 10 · Safety and the five rules

## The question

What can actually hurt you on a data centre site?

## What I understand now

Electric shock and arc flash at switchgear. Stored energy in UPS capacitors and batteries.
Rotating fans and belts. Noise in generator rooms. Fuel. Refrigerant. Ladders.

In Germany, electrical work follows the five safety rules, always in order: disconnect,
secure against reconnection, verify the absence of voltage, earth and short-circuit, cover
nearby live parts.

And the most important rule of all is not on that list: **stop-work authority.** If it
feels unsafe, stop.

## Where it lives in the code

`safety.py`. The gate refuses rule 4 before rule 3. The order is not a suggestion.

## Still learning

The real German training path for electrical work (for example *elektrotechnisch
unterwiesene Person*), and how sites run lock-out and permit systems day to day.

> 💬 **Rubaiya's note:** If I could keep only one chapter, it would be this one.
