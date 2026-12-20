# Contributing to DC Facilities Ops Lab

Thank you for being here. Whether you fix a typo, add a fault you met on a real night
shift, or make the alarm engine smarter, you are very welcome.

## Getting set up (about two minutes)

```bash
git clone https://github.com/rubak714/dc-facilities-ops-lab.git
cd dc-facilities-ops-lab
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

If everything is green, you are ready.

## How we work

- **One idea per pull request.** Small changes get reviewed fast.
- **Tests come with the change.** The guard-rail tests in `tests/test_faults.py` and
  `tests/test_rca.py` will tell you if a new fault is missing a part.
- **No runtime dependencies.** The lab must run on any laptop with plain Python.
  Dev tools (pytest, ruff) are fine.
- **Lint and format before you push:**

  ```bash
  ruff check src tests
  ruff format src tests
  ```

## Adding a new facility fault

1. Inject it in `src/dcops/simulate.py` and add a scenario for it.
2. Teach the alarm engine to see it **from the telemetry only** in `src/dcops/alarms.py`,
   and list the alarms you expect in `EXPECTED_ALARMS`.
3. Describe it in `src/dcops/faults.py` (story, causes, missing evidence, actions,
   prevention, procedure, safety task) and give it an RCA kit in `src/dcops/rca.py`.
4. Run `dcops alarms --scenario <yours> --check` with a few seeds. Precision and recall
   must stay at 100 %.

## Safety

This project never explains how to switch, isolate or open real electrical or mechanical
plant. That work is for authorised, qualified people with an approved method statement.
Pull requests that add step by step switching instructions for real equipment will be
closed, kindly but firmly.

> 💬 **Rubaiya's note:** Questions are welcome, especially the ones that start with "why".
