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
