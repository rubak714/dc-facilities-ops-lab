# Electrical basics

## Volts, amps, watts

- **Voltage (V)** is the push. In Germany: 230 V between a phase and neutral, 400 V
  between two phases.
- **Current (A)** is the flow. It is what heats cables and trips breakers.
- **Power (W)** is the work done. In a simple DC circuit, P = V × I.

## Real, apparent and reactive power

With AC, current and voltage are not always in step. That gives three kinds of power:

| Name | Symbol | Unit | What it means |
|---|---|---|---|
| Real power | P | kW | What actually does work (and turns into heat in a data hall) |
| Apparent power | S | kVA | What the cables and the UPS must carry |
| Reactive power | Q | kvar | Goes back and forth, does no work, still loads the system |

They form a right-angled triangle: S² = P² + Q². The **power factor** is PF = P / S.

```mermaid
flowchart LR
    P["P = 24 kW<br/>real"] --- S["S = 26.7 kVA<br/>apparent"]
    S --- Q["Q = 11.6 kvar<br/>reactive"]
```

That is why a UPS has **two ratings**. A 40 kVA / 36 kW UPS can carry 34 kW at PF 0.9
(37.8 kVA) but not at PF 0.8 (42.5 kVA). Same kW, different answer. Try it:

```bash
dcops power --load 34 --pf 0.9   # fits
dcops power --load 34 --pf 0.8   # kVA is the limit
```

## Three-phase power

Big loads use three phases, 120 degrees apart. For a balanced load:

**I = S / (√3 × V_LL)**

24 kW at PF 0.9 is 26.7 kVA, so at 400 V: 26 667 / (1.732 × 400) ≈ **38.5 A per phase**.

## Phase imbalance

If one phase carries much more than the others, that phase heats up, the neutral carries
current, and breakers can trip early. The lab measures imbalance as the largest deviation
from the average, in percent: L1 182 A, L2 179 A, L3 231 A gives 17.1 %. The round flags
anything above 10 %.

## Voltage tolerance

The public grid in Europe may vary by about ±10 % (EN 50160). Equipment specifications are
often tighter, so the lab's walkthrough limit for UPS output is 400 V ± 5 %.

## PUE

Power Usage Effectiveness = total facility power / IT power. 1.0 would mean every watt goes
to IT. Cooling, UPS losses and lights push it up.

## Self-check

1. A load is 30 kW at PF 0.8. What is S? What is Q?
2. Why can a UPS fail on kVA while it still has kW to spare?
3. Three phases read 100, 100 and 130 A. What is the imbalance, and is it a finding?
4. Why do we care about current more than power when choosing a cable?

> 💬 **Rubaiya's note:** A refresh of my degree, minus the exam stress.
