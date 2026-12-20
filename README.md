<div align="center">

<img src="docs/assets/logo.svg" alt="DC Facilities Ops Lab" width="600">

### Keep the power on, the air cold and everyone safe.

**A Data Center Engineering Operations lab, built with Claude (AI) so I can practise the real job:** run a
simulated data hall for a day, catch power and cooling faults from the BMS readings,
respond inside the SLA, keep maintenance on time, supervise contractors, and write the
reports a manager actually reads.

[![CI](https://github.com/rubak714/dc-facilities-ops-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/dc-facilities-ops-lab/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%20%E2%86%92%203.13-1FC8B5?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/runtime%20dependencies-0-1FC8B5)
![Tests](https://img.shields.io/badge/tests-230%2B%20passing-1FC8B5)
[![License: MIT](https://img.shields.io/badge/license-MIT-FFB000)](LICENSE)

[Quick start](#-quick-start-60-seconds) ·
[Results](#-results-in-numbers) ·
[My own runs](#%EF%B8%8F-my-own-runs) ·
[Why I built this](#-why-i-built-this) ·
[What would I do if...?](docs/what-would-i-do.md) ·
[Role map](docs/role-map.md) ·
[Control room](#%EF%B8%8F-the-control-room) ·
[Pick your day](#-pick-your-day) ·
[Procedures](docs/procedures/README.md) ·
[Safety](docs/safety-culture.md)

</div>

---

## 👋 Hi, I am Rubaiya

**Right now I work as a sortation associate on a logistics floor.** As a woman in tech, I am
really into IT and cloud, and I would gladly start in a data center role such as DCEO
technician, because it would teach me a lot.

I know DCEO technicians are not hired to write code, and that is not why this repo exists.
I finished my B.Sc. in 2019, and I worked with cables and hardware in the university labs
back then. These labs are how I bring that knowledge back up to date, so I arrive on site
with the theory fresh and ready to learn the real plant.

I studied electrical engineering, and I want to work where electrical engineering keeps the
cloud alive: the power and cooling plant of a data centre. So I took the responsibilities of a
DCEO Technician, from the core work to the more senior duties, went through them line by
line, and had a lab built with Claude where every responsibility has something you can run, read or test.

My favourite scenario is the scary one: the grid drops and the generator does not start.
The UPS battery counts down on screen, and the only thing keeping the servers alive is
path B. I asked for it on purpose, because that moment is exactly what this job exists for.

> [!IMPORTANT]
> **Plainly: this is a software simulation, and I have no hands-on facilities, electrical
> or hardware repair experience yet.** I have not worked on live M&E plant, and nothing in
> this repo pretends I have. The plant, the faults and the readings come from code. The
> maths, the alarm logic, the procedures and the safety rules are real. I plan to build the
> hands-on side next, and it goes in my [practice plan](docs/hands-on-lab/README.md), only
> after it happened.
>
> **I have not done hardware troubleshooting recently, and I am looking for an opportunity
> to learn it on a real site.** If you run a data hall and need someone curious, careful
> and keen to start, I would love to hear from you.

---

## 📊 Results in numbers

Every number here comes from running the code, and every row says how to get it again.
They are lab numbers on a simulated hall, not site results.

| What I measured | Result | Run it |
|---|---|---|
| Alarm noise: my engine vs. plain threshold alarms, 200 simulated full days | **41.5 % fewer alarms** (1,200 vs. 2,050), **0 faults missed** | `dcops benchmark` |
| Cooling unit trip, 200 days | **48.3 % fewer alarms**, both real alarms still raised | `dcops benchmark` |
| Drifting temperature sensor, 200 days | Caught by cross-checking two sensors after **108 to 126 min** | `dcops benchmark` |
| Run the spare CRAH too: 4 fans at 75 % instead of 3 at 100 % | **44 % less fan power** for the same air (fan laws, before real losses) | `dcops benchmark` |
| Generator at half load, 200 l tank at 80 % | **17.7 h** of fuel, call the tanker within **13.7 h** | `dcops generator` |
| Generator fails to start, path A battery runs flat | **IT stays up**: path B carries the hall alone | `dcops summary --scenario gen-fail` |
| Code quality | **270 tests, 99 % coverage**, CI on Python 3.10 to 3.13 | `pytest` |

> [!NOTE]
> Why not just say "100 % detection"? Because the simulator and the rules were written
> for the same lab, so that only shows they agree. The **noise cut** is the honest result:
> the same faults, found with far fewer alarms for the night shift to chase. The full
> table and what it does and does not show is in [results](docs/results.md).

---

## 🖥️ My own runs

I installed the lab on my own Windows laptop and ran it myself on 20 December 2026. These
are my screenshots, cropped only to keep my folder names private.

<p align="center"><img src="screenshots/2026-12-20-dcops-help.png" alt="dcops --help listing the commands" width="620"></p>

**`dcops --help`:** one tool, with a command for each part of a shift: briefing, power,
cooling, generator, capacity, alarms and more.

<p align="center"><img src="screenshots/2026-12-20-dcops-generator.png" alt="dcops generator output" width="620"></p>

**`dcops generator`:** a 60 kVA set at half load (24 kW) burns 7.9 l/h, runs 17.7 h on
140 l of usable fuel, and the tanker must be called within 13.7 h.

<p align="center"><img src="screenshots/2026-12-20-dcops-power.png" alt="dcops power output" width="620"></p>

**`dcops power`:** 24 kW at power factor 0.9 is 26.67 kVA and 38.5 A per phase. One UPS
path carries it at 66.7 %, so the hall survives losing the other path.

<p align="center"><img src="screenshots/2026-12-20-dcops-training.png" alt="dcops training output" width="620"></p>

**`dcops training`:** expired, expiring and missing training at a glance, and the real
catch: shift B has nobody valid for LV switching. The red mark is on purpose, because the
command reports a gap as a failure.

---

## 🌉 Why I built this

I have administered cloud infrastructure from the software side, where a server is a line
of Terraform and a click in a portal. My B.Sc. in Electrical, Electronic and Communication
Engineering taught me what sits underneath: machines, power systems, and why a transformer
runs warm. That is why power and cooling make sense to me, and this lab is my step down to
the physical layer that keeps the cloud up. My sibling project
[RackPulse](https://github.com/rubak714/rackpulse) covers the IT and server side of the
same data hall.

---

## 🚀 Quick start (60 seconds)

Python 3.10 or newer. Nothing else. No Docker, no cloud, no internet.

```bash
git clone https://github.com/rubak714/dc-facilities-ops-lab.git
cd dc-facilities-ops-lab
pip install -e .

dcops brief        # the shift briefing: what needs me today?
```

<p align="center"><img src="docs/assets/demo-brief.png" alt="dcops brief: a cooling trip, a utility loss and a sensor drift on one day, four overdue PM tasks, four round findings, three contractor permits on hold and a training gap on shift B" width="820"></p>

One busy simulated day: a cooling unit trips at 06:00, the grid drops on path A at 14:00,
and a sensor starts lying at 18:00. Behind each one, a maintenance task that was late.
(Spoiler: the calendar is the real villain of this story.)

Then try the rest:

```bash
dcops alarms --scenario gen-fail --check   # the alarm engine vs. what really broke
dcops tickets --scenario gen-fail --at 14:15  # the SLA queue, mid-emergency
dcops power --load 34 --pf 0.8             # can ONE UPS path carry it? (no)
dcops cooling --vfd-hz 40                  # N+1 check, airflow, fan affinity laws
dcops capacity --cooling-units 5           # build-out: how many racks still fit?
dcops generator --fuel 40                  # diesel runtime: when must the tanker come?
dcops pm                                   # what maintenance is late?
dcops round                                # check this morning's walkthrough readings
dcops permits                              # contractor permits: GO or HOLD?
dcops training                             # who is allowed to do what, on which shift
dcops safety breaker-isolation             # the checklist BEFORE anyone touches anything
dcops incident -o out/incidents            # incident reports, straight from the data
dcops rca -o out/rca                       # RCA meeting packs with SMEs and owners
dcops summary -o out/trend_summary.md      # the one page a manager reads
dcops dashboard -o out/site.html           # the control room screen, works offline
```

---

## 🗺️ One role, one lab

The core of the role is safety, uptime, monitoring and maintenance. The more senior side
adds rounds and log taking, SLAs, leading RCAs, contractors, training and cabling. Here is
the short version. The [full role map](docs/role-map.md) goes line by line.

| The role asks for | In the lab |
|---|---|
| Safety first, world-class safety culture | Five safety rules **enforced in order** in [`safety.py`](src/dcops/safety.py) |
| 100 % uptime on customer infrastructure | 2N power, N+1 cooling, and a generator that refuses to start |
| Facility monitoring via BMS, PMS and walkthroughs | A simulated BMS, an [alarm engine](src/dcops/alarms.py) and a [round checker](src/dcops/rounds.py) |
| Preventive maintenance to the highest standard | [`pm.py`](src/dcops/pm.py): overdue, due soon, PM compliance |
| Build-out and retrofit | [`capacity.py`](src/dcops/capacity.py): which limit runs out first? |
| Incident reports, trend summaries, recommended actions | [`incidents.py`](src/dcops/incidents.py), [`summary.py`](src/dcops/summary.py), [examples](docs/examples/README.md) |
| Method statements, SOPs, emergency procedures | [Seven procedures](docs/procedures/README.md) in one format |
| UPS, switchgear, ATS, generators, chillers, VFDs, transformers, fire detection | All in the [asset register](src/dcops/data/assets.csv) and the [round](src/dcops/data/walkthrough_round.csv) |
| *Senior:* troubleshoot within SLAs | [`sla.py`](src/dcops/sla.py): respond and resolve clocks |
| *Senior:* lead RCA with SMEs | [`rca.py`](src/dcops/rca.py): five whys, fishbone, who is in the room |
| *Senior:* supervise contractors, train technicians | [`contractors.py`](src/dcops/contractors.py), [`training.py`](src/dcops/training.py) |
| *Senior:* low voltage copper and fibre cabling | [`cabling.py`](src/dcops/cabling.py): 90 + 10 m rule, fibre loss budget |

<p align="center"><img src="docs/assets/power-chain.svg" alt="The simulated site: two independent power paths, each with utility, transformer, ATS with a diesel generator, UPS with battery and PDU, meeting at the IT load" width="100%"></p>

---

## 🛠️ How this was built (honestly)

> [!IMPORTANT]
> **Would you sign a permit to work for someone who hides things?** Me neither. So here
> it is: **Claude, an AI assistant, wrote most of the code, tests and docs in this repo.**

```text
┌──────────────────────────────────────────────────────────────────┐
│  PERMIT TO WORK  PTW-HONESTY                 ⚡ STATUS: APPROVED │
├──────────────────────────────────────────────────────────────────┤
│  Task        : build a DCEO lab that covers the whole role       │
│  Performer   : Claude (most of the code, tests and docs)         │
│  Approver    : Rubaiya (goal, scope, rules, tone, every claim)   │
│  Hazard      : "Did she really build all this alone?"            │
│  Control     : say it first, in writing, right here              │
│  Hold point  : nothing claims experience I do not have           │
│  Back-out    : none needed. The truth does not need a rollback.  │
└──────────────────────────────────────────────────────────────────┘
```

### 🧾 Who did what

| Job | 🤖 Claude | 🙋 Me |
|---|:---:|:---:|
| Picked the role and the goal | | ✅ |
| Decided it must cover every line, including the senior extras | | ✅ |
| Set the rules, the tone and the look | | ✅ |
| Made the big rule: **nothing here claims what I have not done** | | ✅ |
| Wrote most of the code, tests, diagrams and docs | ✅ | |
| Explained HVAC and controls topics that were new to me | ✅ | |
| Brought the electrical engineering degree | | ✅ |
| Asked "but why?" until it made sense | | ✅ |
| Owns this repository and every claim in it | | ✅ |
| Hands-on practice | | 🔧 planned, status next, [see the plan](docs/hands-on-lab/proof.md) |
| Held the coffee ☕ | ❌ *(no hands)* | ✅ |

> [!NOTE]
> **What is mine today is the hunger, and the degree.** The electrical theory is a refresh
> of what I studied. The facilities side I am learning file by file, and I write it down in
> my [learning journey](docs/learning-journey/README.md). My [practice plan](docs/hands-on-lab/proof.md)
> marks every exercise as next, and a row gets a date only when I have really done it.

> [!TIP]
> **I have not run a generator test yet.** But I will read the MOP twice, wait for the hold
> point, ask why, and own the result. **Give me the plant room, and I will learn it.** ⚡

<sub>The full story is in [How this was built](docs/how-this-was-built.md).</sub>

---

## 🎛️ The control room

`dcops dashboard` writes one HTML file that looks like a BMS screen: a **mimic panel** of
both power paths and the cooling plant, and a **slider to replay the day minute by minute**.
Drag it and watch CRAH-2 trip, the generator start and the ATS move.

<p align="center"><img src="docs/assets/dashboard.png" alt="The dashboard replayed to 07:10: CRAH-2 tripped and shown in red, inlet temperature 27.5 C in red, trend charts with the cooling trip shaded and the 27 C limit dashed" width="100%"></p>

<details>
<summary><b>⚡ See the generator failure at 14:12</b></summary>
<br>
<p align="center"><img src="docs/assets/dashboard-gen-fail.png" alt="Mimic panel at 14:12 in the gen-fail scenario: utility A lost, GEN-A not running, UPS-A output lost, PDU-A without supply, UPS-B carrying 27.2 kW and the IT load fed by path B only" width="100%"></p>

Utility A lost, GEN-A never started, UPS-A ran its battery flat and dropped its output. The
IT load is still powered, by path B alone. That is 2N doing its job, and also nine minutes
with no safety net at all.
</details>

Every status has an **icon and a word** as well as a colour (✓ ! ✕). A control room screen
that only works for people who can tell red from green is not finished.

---

## 📅 Pick your day

Every day is seeded, so you and a friend can open the exact same day and compare answers.

| Scenario | What kind of day it is |
|---|---|
| `calm-day` | Nothing breaks. The alarm engine must stay quiet all day. |
| `crah-trip` | Cooling unit CRAH-2 trips at 06:00. |
| `utility-loss` | The grid drops on path A at 14:00. The generator saves the day. |
| `gen-fail` | The grid drops and the generator does **not** start. |
| `sensor-drift` | A supply air sensor starts lying at 18:00. |
| `full-day` | Cooling trip, grid loss and sensor drift on one busy day. *(default)* |

**Puzzle 1.** CRAH-2 just stopped. The other three units have 30 kW of capacity and the
heat load is 26 kW. Nothing is hot yet. Do you call the shift lead now or wait?

<details><summary>Show the answer</summary>

Now. The hall is at N with no spare cooling. In the lab, `COOLING_REDUNDANCY_LOST` raises
at 06:00 and `INLET_TEMP_HIGH` only at 07:10. Those 70 minutes are your gift. Use them:
check the unit, walk the aisles near it, look at the PM history (it was 32 days overdue).
</details>

**Puzzle 2.** The UPS is rated 40 kVA / 36 kW. The load is 34 kW. Can one path carry it
when the other fails?

<details><summary>Show the answer</summary>

It depends on the power factor. At 0.9 it is 37.8 kVA: yes. At 0.8 it is 42.5 kVA: no, the
kVA rating runs out first. Run `dcops power --load 34 --pf 0.8` and see.
</details>

**Puzzle 3.** Two contractors want to start at 10:00: one on UPS-B, one load testing GEN-A.
Both have their paperwork. Do you let them start?

<details><summary>Show the answer</summary>

Not both. One works on path A, the other on path B, at the same time. If anything goes
wrong, the site has no healthy path left. Sequence them. `dcops permits` holds this one for
you, and finds a missing risk assessment as well.
</details>

---

## 🔔 Alarms you can trust

An alarm that cries wolf gets ignored. So every rule has **persistence** (it must be true
for several readings in a row) and some have **hysteresis** (raise above 27 C, clear only
below 26 C). The simulator remembers what it really broke, so the engine can be scored:

<p align="center"><img src="docs/assets/demo-alarms.png" alt="dcops alarms for the gen-fail scenario: utility lost, UPS on battery, generator fail to start, battery low, UPS output lost, with precision 100% and recall 100%" width="680"></p>

`calm-day` raises nothing at all, and no scenario misses a fault. But the real question
is whether persistence and hysteresis earn their place, so `dcops benchmark` runs 200 days
per scenario against plain threshold alarms. On a full day the engine sends **41.5 %
fewer alarms** and misses nothing. The [results page](docs/results.md) has every row.

---

## 🦺 Safety first (and second, and third)

> [!CAUTION]
> This repo never explains how to switch, isolate or open real plant. That is work for
> authorised, qualified people with an approved method statement. The lab teaches the
> discipline around it.

The five safety rules (die fuenf Sicherheitsregeln) are in the code, and the order is not
a suggestion:

```python
gate = SafetyGate.for_task("breaker-isolation")
gate.apply_rule(1)   # Disconnect
gate.apply_rule(4)
# SafetyGateError: Safety rule 4 cannot come before rule 2 (Secure against reconnection).
```

Every checklist ends with the line I like best:

> **Stop-work authority:** if anything feels unsafe, stop and escalate. Nobody will mind.

More in [Safety culture](docs/safety-culture.md): the hazards of a data centre site,
contractors, near misses and the hierarchy of controls.

---

## 📝 Reports a manager actually reads

Every incident report keeps **facts**, **possible causes** and **missing evidence** apart,
links the overdue maintenance automatically, and draws its own timeline. Have a look:

- ❄️ [Cooling unit trip](docs/examples/INC-20261201-01-crah-trip.md): the first alarm came 70 minutes early
- ⚡ [Utility power loss](docs/examples/INC-20261201-02-utility-loss.md): the design working, zero impact
- 🛑 [Generator fails to start](docs/examples/INC-20261201-04-gen-fail-to-start.md): path B alone for 9 minutes
- 🧑‍🤝‍🧑 [RCA meeting pack](docs/examples/RCA-gen-fail-to-start.md): who is in the room, five whys, owners
- 📈 [Trend summary](docs/examples/trend-summary-full-day.md): the page for management

<p align="center"><img src="docs/assets/shift-loop.svg" alt="The shift loop: watch, alarm, respond, report, RCA, fix the process, trend to management, and back to watch" width="100%"></p>

---

## 🏗️ How it is built

```text
src/dcops/
├── power.py · cooling.py · capacity.py      # the engineering maths
├── simulate.py · alarms.py · sla.py         # the BMS, the alarms, the clocks
├── pm.py · rounds.py                        # maintenance and log taking
├── incidents.py · rca.py · summary.py       # the paperwork that makes the plant better
├── safety.py · contractors.py · training.py # people and permits
├── cabling.py                               # copper and fibre
├── dashboard.py · cli.py                    # the control room and the dcops command
└── data/                                    # example register, round, permits, matrix
```

Three choices made on purpose:

1. **Zero runtime dependencies.** It runs on any laptop, even one on a plant room trolley.
2. **The alarm engine cannot cheat.** It sees readings only, never the ground truth.
3. **Every threshold has a name** (`INLET_HIGH_C`, `BATTERY_LOW_PCT`...) at the top of its
   module, so it is easy to find and easy to argue about.

The full tour, with diagrams, is in [docs/architecture.md](docs/architecture.md).

---

## ✅ Quality, because "it works on my laptop" is not an EOP

```bash
pip install -e ".[dev]"
pytest                          # 270 tests, 99 % coverage
ruff check src tests            # lint
ruff format --check src tests   # formatting
```

- **CI on every push** for Python 3.10, 3.11, 3.12 and 3.13.
- A **full shift smoke job** runs every scenario, checks the alarm score, and uploads the
  reports and the dashboard so you can download them.
- **Guard-rail tests:** every fault needs causes, evidence, actions, prevention, a safety
  task and a complete RCA kit, or the build fails.
- **An escaping test** for the dashboard, because asset names are data, and data can be cheeky.

---

## 🔧 Planned hands-on practice

A simulator teaches the logic. It cannot teach how a plant room sounds. So I have a
[practice plan](docs/hands-on-lab/README.md) with fourteen safe exercises: an energy meter
on home devices (real power factor!), a desk fan against the affinity laws, a 24 hour
temperature log, a one-week "round" at home, an RJ45 cable with a deliberate split pair,
a certified first aid course...

Every exercise has the status **next**. I have not done them yet, and I add a date and a
photo to the [progress page](docs/hands-on-lab/proof.md) only after I really do one.
**I am looking for volunteer chances to practise these:** a repair café, community IT
help, a site visit or a day shadowing a facilities team. If you can offer one, I would love
to hear from you.

## 📚 Learn with me

| Read | You will learn |
|---|---|
| [My learning journey](docs/learning-journey/README.md) | What I did not know, how I learned it, what I still need |
| [Electrical basics](docs/knowledge/electrical-basics.md) | kW vs. kVA, power factor, three-phase, imbalance |
| [The power chain](docs/knowledge/power-chain.md) | Grid to server, ATS, generator, UPS, N+1 vs. 2N |
| [What would I do if...?](docs/what-would-i-do.md) | Ten interview scenarios, from a dead generator to a contractor in a hurry |
| [Reading the code](docs/reading-the-code.md) | How to follow this repo without being a coder |
| [Cooling and HVAC](docs/knowledge/cooling-and-hvac.md) | Heat load, CRAHs, chillers, VFDs, affinity laws |
| [Maintenance and monitoring](docs/knowledge/maintenance-and-monitoring.md) | PM, rounds, BMS, EPMS, alarms people trust |
| [Low voltage cabling](docs/knowledge/cabling.md) | Copper channel rules, fibre loss budgets |

Each page ends with self-check questions. No peeking.

---

## 💡 What I care about

<!-- DRAFT for rubaiya: rewrite these in your own words before you share the repo. -->

- **Safety before speed.** A fast fix that hurts someone is a failure, full stop.
- **Honesty over hype.** If I have not done something yet, I say "not yet", and then I go
  and do it.
- **Calm in the loud moments.** Read the alarm twice, check the other path, then act.
- **Write it down.** A good procedure or report helps the next person on shift at 3am.
- **Ask why.** Until the answer is something we can actually fix.

## 🎯 What I am doing next

- [ ] Hands-on exercises from my [practice plan](docs/hands-on-lab/proof.md), each with a date
- [ ] A certified first aid course
- [ ] Explain every module and every number out loud without notes
- [ ] One feature in this lab written and committed by me

---

## 🛣️ Roadmap

- [x] Power and cooling maths, build-out planner
- [x] Simulated BMS with six scenarios and an honestly scored alarm engine
- [x] PM, rounds, SLA tickets, incidents, RCA packs, trend summary
- [x] Contractors, training matrix, cabling checks
- [x] Offline control room dashboard with a replay slider
- [ ] A chiller fault scenario (high condenser pressure on a hot afternoon)
- [ ] Read my own logged sensor data into the alarm engine
- [ ] A week of rounds with trend detection (warm today, warmer tomorrow)

## 🤝 Contributing

Know a fault I missed, or a better five whys? I would love to hear it. Start with
[CONTRIBUTING.md](CONTRIBUTING.md), or use the [new fault form](../../issues/new?template=new_fault.yml).
Please be kind, we follow a [Code of Conduct](CODE_OF_CONDUCT.md).

## 🙏 Acknowledgements

- **[Claude](https://claude.ai)** (Anthropic's AI assistant) was my pair programmer and my
  teacher on this project. It wrote most of the code, tests and docs and explained the
  facilities topics I did not know yet. I directed it, reviewed it, ran it and learned from
  it. The full story is in [How this was built](docs/how-this-was-built.md).
- The five whys come from the Toyota Production System and the fishbone from Kaoru
  Ishikawa. Still the best tools I know to turn a bad night into a better process.
- Every technician who ever wrote a clear MOP and waited at the hold point. You are why the
  lights stay on.

## 📄 License

[MIT](LICENSE). Use it, learn from it, break it on purpose. That is what a lab is for.

<div align="center">
<br>
<sub>Made with curiosity, a lot of tea ☕ and big respect for everyone who keeps the plant running.<br>
If this taught you something or made you smile, a ⭐ would make my day.</sub>
</div>
