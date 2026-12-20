# Planned hands-on practice

Code teaches the logic. Hands teach everything else: how a multimeter probe feels, how
long a "quick" round really takes, how easy it is to read the wrong line on a nameplate.

This is my **plan** for hands-on practice. Every exercise below has the status **next**:
I have not done them yet, and I say so openly. When I do one, I log it here with the date,
the steps, photos and what I learned. Nothing goes in here that did not happen.

> [!TIP]
> **I am looking for volunteer chances to practise these:** a repair café, community IT
> help, a site visit, or shadowing a facilities team for a day. If you can offer one, I
> would love to hear from you.

> [!CAUTION]
> **Safety first, at home too.** Every exercise below is low voltage, or measures from the
> outside with a plug-in meter. I never open a fuse box, a socket, a power supply or
> anything connected to the mains. If something feels unsafe, I stop.

## How it works

1. Pick an exercise from the list (or invent a safe one).
2. Copy [`TEMPLATE.md`](TEMPLATE.md) to `entries/YYYY-MM-DD-short-name.md`.
3. Do it, take photos as I go (into `photos/`).
4. Write the entry honestly, including what went wrong.
5. Add a dated screenshot or photo to the [progress page](proof.md).

## Practice exercises

| # | Exercise | Skills it builds | Links to |
|---|---|---|---|
| 1 | Measure three home devices with a plug-in energy meter: W, VA and power factor | kW vs. kVA, PF | `power.py` |
| 2 | Read five nameplates (laptop charger, router, monitor...) and work out current and VA | Reading ratings | `power.py` |
| 3 | Use a multimeter on AA, 9 V and power bank outputs only: voltage and continuity | Safe meter habits, test the tester | `safety.py` |
| 4 | Run a laptop on battery with a fixed load and compare the time with my own estimate | Battery runtime, why estimates are optimistic | `battery_runtime_minutes` |
| 5 | Log room temperature and humidity for 24 hours with a cheap sensor, then chart it | Trends, dew point | `cooling.py` |
| 6 | Measure a desk fan at each speed with the energy meter and compare with the affinity laws | VFDs, fan laws | `fan_affinity` |
| 7 | Draw the one-line diagram of my flat from the labels on the fuse box (look only, never open it) | One-line diagrams, RCDs, circuits | `power-chain.svg` |
| 8 | Write a MOP with hold points for a household job (for example a smoke alarm battery) | MOP format, hold points, back-out plan | `procedures/` |
| 9 | Do a one-week "round" at home: fridge and freezer temperatures, router temperature, a log sheet | Log taking, spotting trends | `rounds.py` |
| 10 | Crimp an RJ45 cable and test it, including a deliberate split pair | Wiremap, split pairs | `cabling.py` |
| 11 | Complete a certified first aid course (Erste-Hilfe-Kurs) | Real safety skills | `training.py` |
| 12 | Write a five whys for something that broke at home | Root cause thinking | `rca.py` |

## Progress

| Date | Exercise | Entry |
|---|---|---|
| | *My first entry goes here* | |

> 💬 **Rubaiya's note:** This is the part I am most excited about: real practice, logged only after I really do it.
