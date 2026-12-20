# 08 · Maintenance and rounds

## The question

Why does an overdue filter matter so much?

## What I understand now

Because in the lab, the three incidents of the day each have a late PM task behind them:
CRAH-2 was 32 days late for its filter and belt check, BMS-1 30 days late for its
calibration, GEN-A 11 days late for its load bank test. A calendar could have prevented
or caught all three.

Rounds matter for a different reason: a BMS only knows what has a sensor. Eyes, ears and
nose find the rest.

## Where it lives in the code

`pm.py`, `rounds.py`, and the incident reports, which link the overdue PM automatically.

> 💬 **Rubaiya's note:** I used to think rounds were routine. Now I think they are early warnings with shoes on.
