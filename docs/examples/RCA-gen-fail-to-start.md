# RCA pack: INC-20261201-04 Utility loss on path A and the generator fails to start

> [!IMPORTANT]
> Blameless. We look for weak processes and weak barriers, not for a person to blame.

## Who is in the room

- RCA lead (runs the meeting, owns this document)
- Electrical SME
- Generator vendor
- Operations manager

## Agenda (45 minutes)

1. Timeline and facts, read out loud (10 min)
2. Five whys, challenged by the SMEs (15 min)
3. Fishbone: anything we missed? (10 min)
4. Agree mitigations, owners and dates (10 min)

## Facts

- Grid supply on path A was lost for 20 minutes.
- UPS-A ran on battery for 11 minute(s), lowest charge 0 %.
- GEN-A never started.
- UPS-A dropped its output for 9 minutes; UPS-B carried up to 27.4 kW alone (76 % of its rating).
- The IT load stayed powered the whole time.

## Five whys

> [!NOTE]
> A working hypothesis until every item on the missing evidence list is closed.

1. Why did UPS-A drop its output? Its battery ran flat after about 11 minutes.
2. Why did the battery run flat? GEN-A never started, so nothing replaced the grid.
3. Why did GEN-A not start? To be confirmed: starter battery, fuel or control mode.
4. Why was this not caught earlier? The annual load bank test was overdue.
5. Why was the test overdue? The test needs a planned shutdown window that kept moving.

## Fishbone

```mermaid
flowchart LR
    HEAD(["GEN-A GEN_FAIL_TO_START"])
    B0["Equipment"]:::bone --> HEAD
    C00["Starter battery"]:::cause --> B0
    C01["Fuel system"]:::cause --> B0
    B1["Method"]:::bone --> HEAD
    C10["Overdue load bank test"]:::cause --> B1
    C11["No second check of AUTO mode"]:::cause --> B1
    B2["People"]:::bone --> HEAD
    C20["Unclear owner for rescheduling tests"]:::cause --> B2
    B3["Measurement"]:::bone --> HEAD
    C30["No alarm when the generator is not in AUTO"]:::cause --> B3
    classDef bone fill:#0F2A33,color:#FFFFFF,stroke:#00A6A6,stroke-width:2px
    classDef cause fill:#FFF6DD,color:#0F2A33,stroke:#FFB000
    style HEAD fill:#E4572E,color:#FFFFFF,stroke:#7A2614,stroke-width:3px
```

## Mitigations

| Action | Owner | Due | Done |
|---|---|---|---|
| Run and record the overdue load bank test | Electrical technician | | ☐ |
| Add a 'generator not in AUTO' alarm to the BMS | Controls / BMS SME | | ☐ |
| Give rescheduled tests a named owner and a hard deadline | Operations manager | | ☐ |
