# EOP-002 Cooling unit failure in a data hall

> Training document written for this project. Real EOPs are site specific.

**Trigger alarms:** `COOLING_REDUNDANCY_LOST`, then maybe `INLET_TEMP_HIGH`
**Goal:** keep the server inlet temperature inside 18 to 27 C.

## Steps

1. Confirm in the BMS which unit stopped, and its fault code.
2. Check the other units are running and their fans sped up.
3. Tell the shift lead: the hall is now at N, with no spare cooling.
4. Walk the hall: hot spots, open floor tiles, missing blanking panels, doors left open.
5. If the site procedure allows it and it is safe: one reset of the failed unit. If it
   trips again, do not repeat it. Call the vendor.
6. If the inlet keeps rising: escalate, and list the hottest racks for the customer team.
7. When the unit is back: watch the temperature until it is stable below 26 C.

## After

- Incident report: `dcops incident --scenario crah-trip`.
- Check the PM history of the unit. In the lab, CRAH-2 was 32 days overdue for its filter
  and belt check on the day it tripped.

## The lesson

The redundancy alarm comes about 70 minutes before the temperature alarm. Act on the
first one, and the second one may never come.

> 💬 **Rubaiya's note:** The temperature rises slowly, then suddenly. This EOP is for the slowly part.
