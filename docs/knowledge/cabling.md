# Low voltage cabling

The senior version of the role asks for knowledge of network design and low voltage copper and fibre
cabling. Facilities teams look after the cabling for BMS controllers, power meters,
cameras and access control, and often the structured cabling in the data hall too.

## Copper (twisted pair)

- Category 6A is the usual choice for new work: 10 Gbit/s up to 100 m.
- A **channel** is at most **100 m**: a **permanent link** of up to **90 m** (wall outlet to
  patch panel) plus up to 10 m of patch cords (ISO/IEC 11801, TIA-568).
- A certification test checks the **wiremap** (each pair on the right pins, no split
  pairs), length, and the noise between pairs.

A **split pair** passes a simple continuity test but fails at speed, because the twisted
pairs are mixed up. That is why the lab marks `CU-EPMS-007` as FAIL.

## Fibre

| Type | Core | Typical use | Max loss used in the lab |
|---|---|---|---|
| OM3 / OM4 multimode | 50 µm | Inside the data hall, up to a few hundred metres | 3.5 dB/km at 850 nm |
| OS2 single mode | about 9 µm | Between buildings, kilometres | 1.0 dB/km |

## The loss budget

Add up every loss along the link:

**budget = fibre length × loss per km + connector pairs × 0.75 dB + splices × 0.3 dB**

120 m of OM4 with two connector pairs: 0.42 + 1.5 = 1.92 dB. A measured 1.32 dB passes.
A measured 2.10 dB on a 140 m link (budget 1.99 dB) fails, so clean and inspect the
connectors and test again.

Dirty connectors are the number one cause of fibre problems. **Inspect, clean, inspect
again.** And never look into a fibre or an optic: the laser light can be invisible.

```bash
dcops cabling
```

## Self-check

1. A copper run is 93 m from outlet to panel, with 3 m of patch cords. Pass or fail? Why?
2. What is a split pair, and why does a cheap continuity tester miss it?
3. Work out the loss budget for 300 m of OM4 with two connector pairs and one splice.
4. What is the first thing you do when a fibre link fails its loss test?

> 💬 **Rubaiya's note:** I have never crimped an RJ45 for real yet. It is on my list, with a tester.
