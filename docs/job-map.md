# Job map: three job posts, one lab

I built this lab around three Data Center Engineering Operations (DCEO) Technician posts
in Frankfurt. Two of them (FRA88 and FRA89, level L3) share almost the same text. The
third (FRA18, level L4) asks for more: daily log taking, SLA troubleshooting, leading
RCAs, supervising contractors, training other technicians, and low voltage cabling.

So I went through every line of all three and asked one question: **where in this repo
can someone see that I understand this?** This page is the answer.

> [!NOTE]
> Everything here runs on a **simulated** data hall. It shows that I understand the
> work and can think it through. It does not replace hands-on site experience, and I do
> not pretend it does. My real practice is logged separately in the
> [hands-on lab log](hands-on-lab/README.md).

## Responsibilities in all three posts

| The job post says | Where it lives here |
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
