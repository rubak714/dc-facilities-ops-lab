# Low voltage cabling

The FRA18 post asks for knowledge of network design and low voltage copper and fibre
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
