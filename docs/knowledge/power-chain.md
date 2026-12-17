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
