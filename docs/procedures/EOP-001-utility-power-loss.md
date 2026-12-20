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

## If the generator does NOT start (`GEN_A_FAIL_TO_START`)

- This is the most urgent case. The UPS battery is the only source for path A, for minutes.
- Escalate at once to the shift lead and the on-call engineer.
- Watch the battery (`UPS_A_BATTERY_LOW`). Confirm path B can carry the whole load (2N).
- Stop all planned work on path B.
- Only authorised staff try a manual start, following the site procedure.
- Try it yourself: `dcops alarms --scenario gen-fail --advice`.

## While on the generator

- Check fuel and generator alarms every 15 minutes.
- Track runtime and fuel used.
- Work out when the tanker must be called: `dcops generator --fuel <level now>`.

## When the grid returns

- The ATS waits for a stable grid (5 minutes in the lab) before transferring back.
- The generator runs unloaded to cool down, then stops and returns to AUTO.
- Check the UPS battery recharge.

## After

- Incident report: `dcops incident --scenario utility-loss`.
- Ask the grid operator for the fault cause. Plan refuelling.

> 💬 **Rubaiya's note:** Whoever follows this should be able to stay calm. That is the whole idea.
