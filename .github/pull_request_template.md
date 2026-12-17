## What does this change?

<!-- One or two sentences. What problem does it solve, and for whom? -->

## How did you check it?

- [ ] `pytest` passes
- [ ] `ruff check src tests` and `ruff format --check src tests` pass
- [ ] I ran the command by hand (paste it with the seed below)

```
dcops alarms --scenario full-day --seed 7 --check
```

## Safety

- [ ] Not applicable
- [ ] New faults include causes, missing evidence, actions, prevention and a safety task
- [ ] Any new hazard has a control in `safety.py`
- [ ] Nothing here tells anyone how to switch or isolate real plant

## Anything reviewers should look at closely?
