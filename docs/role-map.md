# Role map: one lab, every responsibility

This lab is built around the work of a Data Center Engineering Operations (DCEO)
Technician. The core of the role is the same everywhere: safety, uptime, monitoring and
maintenance of the power and cooling plant. A more senior version of the role asks for
more: daily log taking, SLA troubleshooting, leading RCAs, supervising contractors,
training other technicians, and low voltage cabling.

So I went through every typical responsibility and asked one question: **where in this repo
can someone see that I understand this?** This page is the answer.

> [!NOTE]
> Everything here runs on a **simulated** data hall. It shows that I understand the
> work and can think it through. It does not replace hands-on site experience, and I do
> not pretend it does. My real practice is logged separately in the
> [planned hands-on practice](hands-on-lab/README.md).

## Core responsibilities

| The role asks for | Where it lives here |
|---|---|
| Highest standards for safety, world-class safety culture | [`safety.py`](../src/dcops/safety.py) (five safety rules, enforced in order), [safety culture](safety-culture.md), `dcops safety` |
| Continuous improvement through standard procedures, performance against agreed metrics | [Procedures](procedures/README.md) in one format, [`summary.py`](../src/dcops/summary.py) metrics, PM compliance in [`pm.py`](../src/dcops/pm.py) |
| 100 % uptime on all customer supporting infrastructure | 2N and N+1 maths in [`power.py`](../src/dcops/power.py) and [`cooling.py`](../src/dcops/cooling.py), the `gen-fail` scenario where path B keeps the load alive |
| Preventive maintenance planned and executed to the highest standards | [`pm.py`](../src/dcops/pm.py), the asset register, `dcops pm` |
| Facility monitoring and supervision (BMS, PMS, walkthrough) | [`simulate.py`](../src/dcops/simulate.py) as the BMS, [`alarms.py`](../src/dcops/alarms.py), [`rounds.py`](../src/dcops/rounds.py), the [dashboard](../src/dcops/dashboard.py) |
| Build-out and retrofit | [`capacity.py`](../src/dcops/capacity.py): which limit is reached first, `dcops capacity` |
| React and respond to any customer-impacting event | [EOPs](procedures/README.md), [`faults.py`](../src/dcops/faults.py), `dcops explain` |
| Review incident reports, periodic trend summaries, recommended actions to management | [`incidents.py`](../src/dcops/incidents.py), [`summary.py`](../src/dcops/summary.py), [examples](examples/README.md) |
| Method statements, SOPs, emergency procedures, PM programmes, technical documentation | [MOPs, SOPs and EOPs](procedures/README.md), the [knowledge pages](knowledge/README.md) |
| M&E plant: generators, switchgear, UPS, PDU, AHU, fire detection, building automation | All of them are assets in the [register](../src/dcops/data/assets.csv) and readings in the [round](../src/dcops/data/walkthrough_round.csv) |

## What the senior side adds

| The senior role asks for | Where it lives here |
|---|---|
| Own safety initiatives, remediate safety risks with other teams | Contractor permit checks in [`contractors.py`](../src/dcops/contractors.py), stop-work authority on every checklist |
| UPS, switchgear, breakers, ATS, generators, chillers, HVAC, exhaust fans, VFDs, transformers | ATS sequence in the simulator; chiller, VFD, exhaust fan and transformer readings in the round; fan affinity laws in [`cooling.py`](../src/dcops/cooling.py) |
| Troubleshoot events within internal SLAs | [`sla.py`](../src/dcops/sla.py): tickets, respond and resolve clocks, `dcops tickets` |
| Daily operational readings through rounds and log taking | [`rounds.py`](../src/dcops/rounds.py), [SOP-001](procedures/SOP-001-daily-walkthrough.md) |
| Supervise contractors and technicians | [`contractors.py`](../src/dcops/contractors.py): permits, RAMS, induction, escort, never A and B at once |
| Training and guidance for technicians | [`training.py`](../src/dcops/training.py): training matrix, expiry, shift coverage |
| Lead RCA and meetings with SMEs to finalise mitigations | [`rca.py`](../src/dcops/rca.py): five whys, fishbone, SME list, agenda, owners, `dcops rca` |
| Network design and low voltage copper and fibre cabling | [`cabling.py`](../src/dcops/cabling.py): copper length rules, fibre loss budget, `dcops cabling` |
| Shifts, on-call, noise, heights, manual handling | PPE and hazards in [`safety.py`](../src/dcops/safety.py), the [safety culture](safety-culture.md) page |

## Qualifications

| The role asks for | My honest answer |
|---|---|
| Knowledge of key electrical competencies and theory | B.Sc. in Electrical, Electronic and Communication Engineering. The [electrical basics](knowledge/electrical-basics.md) page is me refreshing it. |
| Bachelor's degree in Electrical or Mechanical Engineering (often preferred) | Yes (EEE), plus an M.Sc. in Communication Systems and Networks |
| Knowledge of mechanical systems, HVAC, controls | Learning: [cooling and HVAC](knowledge/cooling-and-hvac.md), VFDs, chillers, alarm control logic |
| Experience in data center engineering | Not yet. This lab is how I prepare, and I say so openly. |
| Basic experience in relevant work | Not in a data center yet. I am honest about it in [How this was built](how-this-was-built.md). |

> 💬 **Rubaiya's note:** Every line of the role, and where I practised it. The gaps are honest too.
