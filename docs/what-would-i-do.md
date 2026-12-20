# What would I do if...?

Interviewers love a "what would you do if" question. So here are the ones I expect, with
the answers I would give today. They are honest: I have not worked on live plant yet, so
every answer leans on safety, the site procedure and the people who know more than I do.
That is not a weakness. On a data center floor it is the job.

> [!TIP]
> Read the question, cover the answer, and say yours out loud first. Then compare. If
> yours is safer than mine, please open an issue and teach me.

## 1. The generator does not start during the monthly test

First, nothing is lost yet: the grid is still there, that is why we test. I stop, I do
not keep pressing start, and I follow the MOP back-out step. I write down exactly what I
saw: alarms on the panel, fuel level, battery voltage, any sound. Then I call the shift
lead and the generator vendor, and I raise a ticket, because a generator that fails a test
is a generator that would fail a real outage. Honestly, I would rather find this on a
Tuesday test than at 3 am in a storm. Try it: `dcops explain GEN_FAIL_TO_START`.
