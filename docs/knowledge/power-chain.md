# The power chain

<p align="center"><img src="../assets/power-chain.svg" alt="The 2N power chain: utility, transformer, ATS with generator, UPS with battery, PDU, on two paths that meet at the servers" width="100%"></p>

## From the grid to the server

| Step | What it does | What goes wrong |
|---|---|---|
| **Utility (grid)** | Medium voltage (for example 20 kV) from the grid operator | Outages, dips, storms |
| **Transformer (TX)** | Steps medium voltage down to 400 V | Overheating windings, oil or insulation faults |
| **Switchgear and breakers** | Distributes power and protects against faults | Trips, loose connections that get hot (thermal imaging finds them) |
| **ATS** (automatic transfer switch) | Picks the grid or the generator | Fails to transfer, or transfers back too fast |
| **Generator** | Diesel engine and alternator for long outages | Fails to start (starter battery, fuel, left in manual) |
| **UPS** | Batteries bridge the seconds until the generator is ready, and clean the power | Battery ageing, overload, bypass faults |
| **PDU** | Spreads power to the racks | Breaker trips, overloaded outlets |
| **Server PSUs** | Each server has two, one on path A and one on path B | One PSU fails, the other carries on |

## Redundancy: N, N+1 and 2N

- **N:** exactly what the load needs. One failure and you are short.
- **N+1:** one spare module. One module can fail.
- **2N:** two complete, independent systems. A whole path can fail, or be shut down for
  maintenance, and the other carries everything.

```python
>>> from dcops import power
>>> power.redundancy(36, 1, "2N").after_one_failure_kw
36
```

The catch with 2N: each path must stay **below 50 %** of its rating in normal use, or it
cannot take the other path's load when it has to. That is why the walkthrough round flags
a UPS above 50 %.

## A grid outage in the lab

1. 14:00 the grid drops on path A. UPS-A carries the load on battery.
2. GEN-A starts. 14:01 the ATS moves path A onto the generator.
3. 14:20 the grid comes back. The ATS waits five minutes to be sure it is stable.
4. 14:25 back on the grid. The generator runs unloaded for five minutes to cool down.

And in the `gen-fail` scenario, the generator never starts. UPS-A runs its battery flat in
about eleven minutes and drops its output. Path B carries the whole site alone. Nothing goes
dark, but for nine minutes the site has no electrical redundancy at all.

## Battery runtime, roughly

Usable energy (Wh) ÷ battery load (W). The lab uses 480 V × 7 Ah × 80 % usable = 2.7 kWh.
At 14:00 UPS-A carries about 13.5 kW (half of the IT load). After inverter losses the
battery has to give about 14.3 kW, which lasts about 11 minutes. Real
batteries give less as they age or get warm, which is why the round checks battery
temperature.

## Self-check

1. Why must each path in a 2N design stay below 50 % load?
2. Why does the ATS wait before moving back to the grid?
3. What three things would you check first if a generator failed to start?
4. Why is a UPS on battery a CRITICAL alarm even if the IT load is fine?
