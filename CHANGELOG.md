# Changelog

All notable changes to this project are written down here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Generator fuel maths and `dcops generator`: burn rate, runtime above the reserve,
  when to call the tanker, and warnings for wet stacking and low headroom.
- `dcops benchmark`: the alarm engine against plain threshold alarms over 200 days per
  scenario, sensor drift detection time, and the fan power saving from running the spare
  CRAH. Results in `docs/results.md`, checked by CI.

## [0.1.0] - 2026-12-17

### Added

- Power maths: kW, kVA, kvar, three-phase current, UPS path check for 2N, redundancy
  schemes, battery runtime, PUE and phase imbalance.
- Cooling maths: heat load, airflow, N+1 check, ASHRAE inlet range, dew point, chilled
  water, fan affinity laws and VFD speed.
- Build-out planner that finds the binding limit (UPS kW, UPS kVA or cooling N+1).
- A simulated data hall with six scenarios and ground truth.
- An alarm engine with persistence and hysteresis, scored against the ground truth.
- Preventive maintenance tracker, walkthrough round checker, SLA tickets.
- Incident reports, RCA meeting packs and a management trend summary.
- Contractor permit checks, a training matrix and copper and fibre cabling checks.
- A safety gate built on the five safety rules.
- The `dcops` command line and an offline control room dashboard with a replay slider.

> 💬 **Rubaiya's note:** I like a changelog. It is a diary that only talks about the work.
