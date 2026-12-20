# Reading the code without being a coder

A DCEO technician is not hired to write software. The job is power, cooling, safety and
maintenance. Some sites like a technician who can read a script or tidy a spreadsheet, but
nobody expects you to build tools like this one. **Claude (AI) wrote the code in this repo.**
I chose what it should do, checked the numbers and asked "why?" a lot.

So this page is how I read it, and how you can too.

## Read three things, skip the rest

1. **The first line of each file** says who wrote it.
2. **The text in triple quotes at the top** says what the whole file is for, in plain words.
3. **The first line under each `def` or `class`** says what that one piece does, in one
   sentence. For example, in `generator.py`:

   ```python
   def fuel_burn_l_per_h(load_kw, rated):
       """Diesel burnt per hour at this load (straight line model, see module notes)."""
   ```

You can stop there. The lines below are the steps a computer needs. A person does not.

## Run it instead of reading it

The fastest way to understand a file is to run its command and look at the answer:

| File | Run this | It answers |
|---|---|---|
| `power.py` | `dcops power` | Can one UPS path carry the whole load? |
| `generator.py` | `dcops generator` | How long does the fuel last? |
| `alarms.py` | `dcops alarms --scenario gen-fail` | What did the alarms see? |
| `safety.py` | `dcops safety breaker-isolation` | What must be done before the work starts? |

Then check one number by hand with the [knowledge pages](knowledge/README.md). If the
calculator and the tool agree, you understand the file well enough for an interview.

> 💬 **Rubaiya's note:** I can explain what every file does and why. I cannot write it all
> from scratch yet, and I am fine saying so.
