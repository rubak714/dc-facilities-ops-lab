# SOP-001 Daily walkthrough round

> Training document written for this project. A real site uses its own approved SOP.

**Purpose:** find problems early by reading key values on every critical asset once per
shift.
**Frequency:** every shift. **Duration:** about 45 minutes.
**PPE:** safety shoes, hearing protection in generator and plant rooms, a torch.
**Rule:** read and record only. Do not open panels or operate equipment during the round.

## Route and readings

| Order | Asset | Readings | Example limit |
|---|---|---|---|
| 1 | UPS-A, UPS-B | Load %, battery temperature, output voltage, active alarms | Load below 50 % each (2N), battery 15 to 27 C, 380 to 420 V |
| 2 | GEN-A, GEN-B | Fuel level, coolant heater, starter battery voltage, leaks, panel in AUTO | Fuel at least 75 %, starter battery 24 to 28.8 V |
| 3 | ATS-A, ATS-B | Position | On the normal source unless there is a logged reason |
| 4 | TX-1 | Winding temperature | Below the nameplate alarm level |
| 5 | LV switchgear | Phase currents L1, L2, L3, breaker positions, smell or noise | Imbalance at most 10 % |
| 6 | CH-1 chiller | Leaving and entering chilled water temperature | About 6 to 12 C out, 10 to 18 C back |
| 7 | CRAH-1 to 4, VFD-AHU-1 | Running status, supply air, VFD frequency and heatsink temperature | Supply 16 to 21 C, heatsink below 70 C |
| 8 | EF-1 exhaust fan | Vibration | Below 4.5 mm/s |
| 9 | Data hall | Cold aisle inlet, humidity, blanking panels, doors closed | Inlet 18 to 27 C, RH 20 to 70 % |
| 10 | FD-1 fire panel | Normal, fault or disabled zones | Must be normal |

## After the round

1. Enter the readings in a CSV like [`walkthrough_round.csv`](../../src/dcops/data/walkthrough_round.csv)
   and run `dcops round my-round.csv`.
2. Every reading out of limits becomes a ticket with the asset, the value and the limit.
3. Anything that could affect customers (fire panel fault, UPS alarm, cooling at N): tell
   the shift lead **now**, do not wait for the end of the round.
4. Compare with the last rounds. A slow trend (a battery a little warmer every day)
   matters even inside the limits.

> 💬 **Rubaiya's note:** Comfortable shoes, a log sheet and curiosity. That is my whole kit list.
