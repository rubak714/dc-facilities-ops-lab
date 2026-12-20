# SOP-002 Alarm response and escalation

> Training document written for this project. Real escalation paths are site specific.

**Purpose:** respond to every BMS alarm the same calm way, inside the SLA.
**Applies to:** all alarms from the BMS and EPMS.

## The first five minutes

1. **Acknowledge** the alarm in the BMS so the team knows someone is on it. This starts
   the response clock in `sla.py`.
2. **Read it twice.** Which asset, which path, which value?
3. **Check the other side.** If path A alarms, is path B healthy? If one CRAH alarms, are
   the others running?
4. **Decide the priority:**

| Priority | Means | Example targets in the lab |
|---|---|---|
| P1 | Customer load at risk, or power redundancy lost | respond 5 min, resolve 4 h |
| P2 | Cooling redundancy lost, or a critical system degraded | respond 15 min, resolve 8 h |
| P3 | Something is not right, but the design still covers it | respond 1 h, resolve 72 h |

5. **Tell the shift lead** for every P1 and P2, with facts: time, asset, value, impact.

## Then

- Open the EOP for the alarm (the alarm advice in `dcops alarms --advice` names it).
- Before any hands-on work: `dcops safety <task>`.
- Keep a timeline. You will need it for the incident report.

## Escalation ladder

```mermaid
flowchart TD
    A["Alarm acknowledged"] --> B{"Customer load at risk?"}
    B -- yes --> P1["P1: shift lead + on-call engineer now"]
    B -- no --> C{"Redundancy lost?"}
    C -- yes --> P2["P2: shift lead within 15 min"]
    C -- no --> P3["P3: ticket, fix in normal hours"]
    P1 --> V["Vendor or SME if not fixed fast"]
    P2 --> V
```

> 💬 **Rubaiya's note:** Acknowledge, assess, act, record. In that order, even when the alarm is loud.
