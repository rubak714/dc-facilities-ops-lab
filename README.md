<div align="center">

<img src="docs/assets/logo.svg" alt="DC Facilities Ops Lab" width="600">

### Keep the power on, the air cold and everyone safe.

**A Data Center Engineering Operations lab I built to practise the real job:** run a
simulated data hall for a day, catch power and cooling faults from the BMS readings,
respond inside the SLA, keep maintenance on time, supervise contractors, and write the
reports a manager actually reads.

[![CI](https://github.com/rubak714/dc-facilities-ops-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/dc-facilities-ops-lab/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%20%E2%86%92%203.13-1FC8B5?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/runtime%20dependencies-0-1FC8B5)
![Tests](https://img.shields.io/badge/tests-230%2B%20passing-1FC8B5)
[![License: MIT](https://img.shields.io/badge/license-MIT-FFB000)](LICENSE)

[Quick start](#-quick-start-60-seconds) ·
[Job map](docs/job-map.md) ·
[Control room](#%EF%B8%8F-the-control-room) ·
[Pick your day](#-pick-your-day) ·
[Procedures](docs/procedures/README.md) ·
[Safety](docs/safety-culture.md)

</div>

---

## 👋 Hi, I am Rubaiya

I studied electrical engineering, and I want to work where electrical engineering keeps the
cloud alive: the power and cooling plant of a data centre. So I took three DCEO Technician
job posts for Frankfurt (FRA88, FRA89 and FRA18), went through them line by line, and
built a lab where every responsibility has something you can run, read or test.

My favourite scenario is the scary one: the grid drops and the generator does not start.
The UPS battery counts down on screen, and the only thing keeping the servers alive is
path B. I built it on purpose, because that moment is exactly what this job exists for.

> [!IMPORTANT]
> **Everything here runs on a simulated data hall.** The plant, the faults and the
> readings come from code. The maths, the alarm logic, the procedures and the safety rules
> are real. I have not worked on live M&E plant yet, and nothing in this repo pretends I
> have. My real hands-on practice goes in a [separate log](docs/hands-on-lab/README.md),
> only after it happened.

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
