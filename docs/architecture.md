# How the lab is built

The lab is a small Python package called `dcops` with no runtime dependencies. One idea
runs through all of it: **the simulator knows the truth, the alarm engine does not.** The
simulator breaks things on purpose and remembers what it broke. The alarm engine only sees
the readings, like a real BMS. That is why "precision 100 %, recall 100 %" means something.

## Data flow

```mermaid
flowchart LR
    SIM["simulate.py<br/>one day, 1440 readings"]:::core --> AL["alarms.py<br/>persistence + hysteresis"]:::core
    SIM -. ground truth .-> SC["score()<br/>precision / recall"]:::check
    AL --> SC
    AL --> TK["sla.py<br/>tickets + clocks"]
    AL --> INC["incidents.py<br/>facts vs. guesses"]
    REG[("assets.csv")] --> PM["pm.py"]
    RND[("walkthrough_round.csv")] --> RO["rounds.py"]
    PM --> INC
    INC --> RCA["rca.py<br/>SME meeting pack"]
    AL --> SUM["summary.py<br/>for management"]
    PM --> SUM
    RO --> SUM
    SUM --> DASH["dashboard.py<br/>one offline HTML file"]:::out
    SIM --> DASH
    classDef core fill:#12313B,color:#E8F1F2,stroke:#1FC8B5,stroke-width:2px
    classDef check fill:#2B2410,color:#E8F1F2,stroke:#FFB000
    classDef out fill:#1FC8B5,color:#0B1F26,stroke:#0B1F26
```
