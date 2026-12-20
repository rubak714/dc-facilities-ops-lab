# 05 · When the generator does not start

## The question

What is the worst ten minutes on a site?

## What I understand now

The grid drops, and the generator does not start. The UPS battery is now the only thing
between path A and darkness, and it lasts minutes, not hours. In the lab it runs flat
after about eleven minutes and UPS-A drops its output. Path B carries the whole site.

Nothing goes dark, because the site is 2N. But for nine minutes there is no electrical
redundancy at all. One more fault, one wrong switch on path B, and the hall goes down.
That is why EOP-001 says: stop all planned work on path B.

## Where it lives in the code

The `gen-fail` scenario, five alarms in order, and the mimic panel on the dashboard.

## How I checked it

`dcops alarms --scenario gen-fail --check`, and drag the dashboard slider to 14:12.

## Still learning

What really makes generators fail to start, from people who have seen it.

> 💬 **Rubaiya's note:** My favourite scary scenario. I would still like to never see it for real.
