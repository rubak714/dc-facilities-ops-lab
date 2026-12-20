# 04 · N+1 and 2N

## The question

What does "redundant" really protect you from?

## What I understand now

- **N+1** protects you from **one module** failing: one CRAH, one UPS module.
- **2N** protects you from **a whole path** failing, or being shut down for maintenance.

The part I had not thought about: in 2N, each path must stay **below 50 %** in normal
use. Otherwise it cannot take the other path's load on the day it has to. That is why the
walkthrough round flags a UPS above 50 %, even though nothing is "wrong" yet.

## Where it lives in the code

`power.redundancy()` and the `2N_CAPACITY_EXCEEDED` alarm.

## Still learning

Distributed redundancy designs (like "4 to make 3"), which large sites use instead of
pure 2N.

> 💬 **Rubaiya's note:** 2N means you plan for the bad day on a good day.
