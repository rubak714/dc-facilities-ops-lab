# Examples

Real output from the lab, so you can read it without installing anything. Every file here
was written by `dcops` from a simulated day. Nothing is from a real site.

| File | Made with | What to look at |
|---|---|---|
| [INC-20261201-01 Cooling unit trip](INC-20261201-01-crah-trip.md) | `dcops incident` | The redundancy alarm came 70 minutes before the temperature alarm |
| [INC-20261201-02 Utility power loss](INC-20261201-02-utility-loss.md) | `dcops incident` | The design working: 20 minutes without the grid, zero impact |
| [INC-20261201-03 Sensor drift](INC-20261201-03-sensor-drift.md) | `dcops incident` | The sensor lied, the room was fine |
| [INC-20261201-04 Generator fails to start](INC-20261201-04-gen-fail-to-start.md) | `dcops incident --scenario gen-fail` | Path B carried the whole site for 9 minutes |
| [RCA pack for the generator failure](RCA-gen-fail-to-start.md) | `dcops rca --scenario gen-fail` | Who is in the room, five whys, fishbone, owners |
| [Trend summary for the full day](trend-summary-full-day.md) | `dcops summary` | The page a manager reads first |

> [!NOTE]
> Incident 04 comes from a separate simulated day (`gen-fail`). I renumbered it so all four
> examples sit together.

> 💬 **Rubaiya's note:** These reports are written by the code. I read every one as if my manager wrote back.
