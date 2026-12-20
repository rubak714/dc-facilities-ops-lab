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

## 2. You find water under the raised floor

Water and electricity, the worst duo since cats and Christmas trees. I do not lift tiles
or step in it. I check where it is and where the power is, report it straight away to the
shift lead and the BMS, and keep people out of the area. Then we find the source: a CRAH
drain, a chilled water pipe, condensation. Once it is safe, I log it with photos. A small
leak today is a big incident next week if nobody writes it down.

## 3. A contractor wants to skip lockout/tagout because "it will only take five minutes"

Then it will only take five minutes to do it safely too. I stop the work, politely and
firmly. No valid isolation, no work, whoever is asking. I check the permit, call the shift
lead or the authorised person, and wait. I would rather be the annoying person for five
minutes than the one writing an incident report for five months. `dcops permits` says HOLD
for a reason.

## 4. UPS-A goes on battery at 3 am and you are alone on shift

I read the alarm before I react. UPS on battery means the input is gone: is it the grid,
the ATS, or the UPS itself? I check whether the generator started and took the load. If
yes, I watch fuel, battery and alarms and call it in. If no, the clock is running: battery
minutes, not hours. I follow the EOP, call the on-call engineer immediately, and make sure
path B is healthy, because path B is now carrying the dream. Coffee comes after.

## 5. A server team asks you to "just reset that breaker" for them

I am not allowed to, unless I am authorised for that switching and it is on an approved
procedure. A tripped breaker tripped for a reason, and resetting it can feed straight into
the fault again. I would ask what happened, check the load and the alarms, and get the
authorised person and the right procedure. Being helpful does not mean being fast. It
means being right.

## 6. You made a mistake. What was it, and what did you do?

The honest one from this project: at first I nodded along to code I did not fully
understand. Then I stopped, said so, and asked for every part to be explained in plain
words. Lesson learned: "I do not follow" said early saves everyone time. On a real site,
if I make a mistake, I say it straight away. A mistake told early is a fix. A mistake
hidden is an incident.

## 7. An alarm keeps flapping, raising and clearing every minute

Annoying, but useful. A flapping alarm usually means a reading sitting right on its
threshold, a loose sensor, or a fault that comes and goes. I would not just silence it. I
would look at the trend, check the sensor against a second reading, and raise a ticket for
the BMS team to review the threshold or the sensor. This lab benchmark shows why: the same
faults, 41.5 % fewer alarms once persistence and hysteresis are in.

## 8. The interviewer asks something you do not know

I say: "I do not know that yet. Here is how I would find out: the site procedure, the
equipment manual, and the senior technician." Then I tell them what I do know that is
close to it. Guessing about electrical plant is how people get hurt. Saying "I do not
know" is free.

## 9. Two alarms at the same time: a P1 cooling alarm and a P3 light out in the corridor

Easy one, and still worth saying out loud: the P1 first, every time. Cooling loss can take
down a hall in minutes. The corridor light can wait, and I log it so it does not get
forgotten. Priority is not about which alarm is loudest. It is about what happens if I
wait.

## 10. Why do you want a facilities job when you have done IT and cloud?

Because I have seen the cloud from the software side, and I want to see what keeps it up.
My degree is in electrical engineering, so power and cooling are where my head already
goes. I currently work on a busy logistics floor, so shifts, safety briefings and
physical work are normal for me. I want to learn the plant properly, from people who have
done it for years.

## How I would end any of these answers

Safety first, follow the procedure, tell the right person early, and write it down. If I
remember those four, I can handle a lot, even on a night when the coffee machine is the
only thing in the building that is not alarming.

> 💬 **Rubaiya's note:** These are my answers today, before any real site. I expect them to
> get better, and I hope someone on a real night shift corrects me.
