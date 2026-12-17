# EOP-001 Utility power loss on one path

> Training document written for this project. Real EOPs are site specific.

**Trigger alarms:** `UTILITY_A_LOST`, `UPS_A_ON_BATTERY`
**Goal:** keep the IT load powered, confirm the backup chain worked, tell the right people.

## First five minutes

1. **Stay calm, stay safe.** Do not enter switch rooms alone.
2. Confirm in the BMS / EPMS: which path lost the grid? Is the other path healthy?
3. Confirm the generator started (`GEN_A_ON_LOAD`, or the generator running status).
4. Confirm the ATS transferred and the UPS left battery mode.
5. Tell the shift lead the facts: time, path, generator status, UPS status, customer impact
   yes or no.
