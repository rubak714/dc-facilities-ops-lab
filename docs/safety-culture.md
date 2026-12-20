# Safety culture

Every description of this role I have read starts with the same line: *the highest
standards for safety.* Not uptime. Not speed. Safety. So it comes first here too.

> [!CAUTION]
> This repository does not teach anyone how to switch, isolate or open real electrical or
> mechanical plant. That work is done only by authorised, qualified people, with an
> approved method statement, on the site's own procedures. The lab teaches the
> **discipline** around that work, nothing more.

## The five safety rules

In Germany, electrical work follows the five safety rules (die fuenf Sicherheitsregeln)
from DIN VDE 0105-100 / EN 50110-1. Always all five, always in this order:

| # | Rule | Deutsch |
|---|---|---|
| 1 | Disconnect | Freischalten |
| 2 | Secure against reconnection | Gegen Wiedereinschalten sichern |
| 3 | Verify the absence of voltage | Spannungsfreiheit feststellen |
| 4 | Earth and short-circuit | Erden und Kurzschliessen |
| 5 | Cover or fence off nearby live parts | Benachbarte, unter Spannung stehende Teile abdecken |

In the code, `SafetyGate.apply_rule()` refuses to accept rule 4 before rule 3. A tiny
thing, but I like that the order is not a suggestion:

```python
gate = SafetyGate.for_task("breaker-isolation")
gate.apply_rule(1)
gate.apply_rule(4)
# SafetyGateError: Safety rule 4 cannot come before rule 2 (Secure against reconnection).
```

## What can hurt you on a data centre site

| Hazard | Where | Main control |
|---|---|---|
| Electric shock | Switchgear, PDUs, UPS | Five safety rules, test the tester before and after |
| Arc flash | Switchgear, breakers | Arc-rated PPE, approved MOP, stand to the side |
| Stored energy | UPS capacitors, batteries | Wait the discharge time, verify with a meter |
| Batteries | Battery rooms | Face shield, acid-resistant gloves, ventilation (hydrogen) |
| Rotating parts | Fans, belts, generators | Lock off, wait for a full stop, guards on |
| Noise | Generator rooms | Hearing protection (the role descriptions mention it too) |
| Fuel | Generator yard | Spill kit, no ignition sources |
| Refrigerant | Chillers, CRAHs | Only certified people open the circuit |
| Heights | Ladders, cable trays, sensors | Right ladder, three points of contact, a second person |
| Manual handling | Filters, floor tiles, batteries | Lift with the legs, ask for help, trolleys |

`dcops safety <task>` prints the full checklist for a task: these hazards, their
controls, the PPE, and the four checks that are on every list.

## The four checks on every list

1. Permit to work or approved MOP in hand, and the shift lead knows the job is starting.
2. PPE checked and worn.
3. Work area clear, lit and fenced off where needed.
4. **Stop-work authority.** If anything feels unsafe, stop and escalate. Nobody will mind.

## Contractors

Most maintenance is done by specialist contractors. The DCEO technician keeps them safe
and keeps the customer load safe. `dcops permits` checks every permit to work for an
approved MOP, a risk assessment (RAMS), a site induction and an escort on critical plant.
And one rule above all: **never work on path A and path B at the same time.**

## Near misses are gifts

A near miss is an accident that did not happen, this time. Reporting it costs five minutes
and might save someone's hand next month. A good safety culture thanks the person who
reports it. A bad one makes them regret it.

## Hierarchy of controls

From best to weakest: **eliminate** the hazard (do the work de-energised), **substitute**
(a safer method), **engineering controls** (guards, interlocks, barriers),
**administrative controls** (permits, MOPs, training), and last of all **PPE**. PPE is the
last line, never the first.

> 💬 **Rubaiya's note:** I would rather be the person who asks one question too many than one too few.
