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

## A utility loss, minute by minute

```mermaid
sequenceDiagram
    participant G as Grid (path A)
    participant U as UPS-A
    participant Gen as GEN-A
    participant ATS as ATS-A
    participant B as BMS alarms
    G->>U: 14:00 supply lost
    U->>B: UPS_A_ON_BATTERY (CRITICAL)
    G->>B: UTILITY_A_LOST (CRITICAL)
    Gen->>ATS: 14:00 engine starts
    ATS->>U: 14:01 path A moves to the generator
    ATS->>B: GEN_A_ON_LOAD (MAJOR)
    G->>ATS: 14:20 grid is back
    Note over ATS: waits 5 min for a stable grid
    ATS->>U: 14:25 back to the grid
    Note over Gen: runs 5 min unloaded to cool down, then stops
```

## The life of an alarm

The inlet alarm needs three hot readings in a row to raise, and it only clears below
26 C. Without that gap (hysteresis) it would flap on and off around 27 C.

```mermaid
stateDiagram-v2
    [*] --> Normal
    Normal --> Pending: reading above 27 C
    Pending --> Normal: next reading is fine
    Pending --> Raised: 3 readings in a row
    Raised --> Raised: 26 to 27 C (hysteresis band)
    Raised --> Normal: reading below 26 C
```
