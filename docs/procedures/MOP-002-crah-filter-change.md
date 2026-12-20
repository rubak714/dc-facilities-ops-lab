# MOP-002 CRAH-2 filter change and belt check

> Training document written for this project to practise the MOP format.
> Real steps come from the manufacturer manual and the site's approved MOP.

| Field | Value |
|---|---|
| Asset | CRAH-2, data hall 1 |
| PM task | Quarterly filter change and belt check (32 days overdue in the lab) |
| Customer risk | Medium. The hall runs at N while CRAH-2 is off. |
| Roles | Performer (mechanical technician or contractor), Verifier, Approver (shift lead) |
| Duration | About 45 minutes |
| Safety checklist | `dcops safety crah-filter-change` |

## Risk assessment

| Hazard | Control |
|---|---|
| Hall at N with no spare cooling | Check the other three units first; do it at low load; watch inlet temperatures |
| Rotating fan and belt | Isolate at the local isolator, lock off, wait for a full stop |
| Electric shock | Isolation by an authorised person, five safety rules |
| Dust | Gloves, glasses, dust mask, bag the old filters |

## Before you start

- [ ] CRAH-1, 3 and 4 running with no alarms
- [ ] Inlet temperatures normal, IT load not near its peak
- [ ] No other cooling work planned at the same time
- [ ] New filters of the right size and class, belt in stock

## Steps

| # | Action | Performer | Verifier |
|---|---|---|---|
| 1 | Tell the BMS operator that CRAH-2 will be off; expect `COOLING_REDUNDANCY_LOST` | ☐ | ☐ |
| 2 | Stop CRAH-2 from its controller, then isolate and lock off at the local isolator | ☐ | ☐ |
| 3 | **Hold point:** fan fully stopped, lock and tag in place | ☐ | ☐ |
| 4 | Replace the filters, note the old filter condition (photo) | ☐ | ☐ |
| 5 | Check belt tension and wear; replace if worn | ☐ | ☐ |
| 6 | Remove tools, close panels, remove the lock and tag | ☐ | ☐ |
| 7 | Restart CRAH-2 | ☐ | ☐ |
| 8 | **Hold point:** unit running, no alarms, redundancy alarm cleared | ☐ | ☐ |
| 9 | Update `last_done` in the PM register | ☐ | ☐ |

## Back-out plan

If inlet temperatures rise during the work: stop, close the unit up and restart it. Finish
another day.

> 💬 **Rubaiya's note:** Probably the least glamorous MOP here, and one of the most useful.
