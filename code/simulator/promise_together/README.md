# One failed machine, fixed by promising together
31 December 2026. [Plan and marks](PLAN.md), [the maths](maths.txt). Simulation on dates studied before: checks, not proof.

**In a state-wide shortage, 32 lines give the utility one figure, 5 to 7% below the sum of their own. With one of their machines failing on every evening, that figure was missed on at most 0.2% of evenings. A line alone misses 97% when one of its machines fails.** The machines are no safer. The promise is spread, so one failure is about 2% of it instead of half.

> **Audited the same day in [folder 34](<../34 Audit and 100 times/README.md>).** On a typical line the result holds: 0.12% and 0.22% missed. With the full kit, adding the figures up already misses nothing, so this rule earns no credit there. "100 times" is impossible for the saving, but not for the dark hours left: see folder 34.

## Results against the marks
| Part | Verdict | Numbers, later dates |
|---|---|---|
| Group figure, shortage mode | **Passes all marks** | 32 lines: 0.0 to 0.2% missed, also with a machine stopped. 24 lines: the same, margin 7 to 10% |
| Group figure, line mode | Keeps promises, **fails the cost mark** | At most 1.2% missed on stressed evenings with a stop. Margin 8% (full kit), 14 to 15% (typical line); 11 and 19 to 20% with 24 lines. Mark 10% |
| Gauge learner | **Passes** | Gauges up to 10% wrong: at most 0.06% missed (0.5% with a stop too). Uncorrected, a typical line's group misses up to 100% |
| Early surge | Covered only if few lines have it | On 1 or 2 of 32 lines: at most 1.1% missed. On 4: 9 to 74%. On all: 77 to 100% |
| Top-up at 19:00 and 20:00 | **Fails again** | Full kit 0.4 fewer dark hours in Uttar Pradesh, but more late cuts (26 to 33 of 100 hours). Typical line: nothing |
| Battery at the substation | **Passes** | Typical line 0.55 fewer dark hours. It then no longer guards one line |
| Cut streets, not lines | **Passes, the biggest gain** | Typical line 22.5 dark hours, 23% less than today (19% against the same finer switching without Sandhya). Full kit 20.6, 30% less |

The margin has a price: a typical line goes from 25.15 to 25.35 dark hours, the full kit from 23.5 to 23.65.

## Can it be 100 times better?
- **Dark hours: no.** Sandhya removes 4.1 of 29.3. Removing all of them is 7.1 times that. No design can pass it.
- **Missed promises when one machine fails: yes**, from about 97% to 0.2% or less, over 400 times fewer. This is one measure, in simulation, and it compares a failure in one line with a failure somewhere in 32.
- **Money** ([money.txt](money.txt)): a typical line costs INR 3.4 per home per month for each dark hour saved. With street switches 2.3. Pump timers, switches and a supported grid battery at the substation: 1.2, about 2.8 times better. Removing 90% of dark hours would cost about INR 32 a home a month with support and 53 without, mostly battery. Prices are assumed.

## Limits
- It assumes that machines fail separately. If every battery fails at 19:00, the shortage figure is missed on 39 to 56% (full kit) or 100% (typical line) of evenings. Four stops at once on a typical line: 21 to 29%.
- Failure odds are the simulator's own (5% of evenings out, half by surprise). Real odds are unknown.
- The gauge error is constant and proportional. Drift and a gauge that is wrong only near empty were not tested.
- Street switching needs a remote switch on every street and the utility's consent. We found no source for the price. INR 25,000 each is a guess.
- In Uttar Pradesh all 32 lines mostly share one demand record.

## What went wrong on the way
- The first try failed on a typical line: after a stop, the line drained its other store. The rule now spends every store evenly. ([first try](first_try_dev.txt))
- The second margin formula was worse in line mode, so line mode keeps the first.
- `money.py` first lost the substation battery's power when a line was cut. Found by comparing with `fair.txt`, fixed. `season.py` and `gauges.py` each stopped once on a script error, before giving a result.

## Files
`controller/shortage/policy.hpp` is the new shortage rule, `controller/gauge.hpp` the learner. Line mode is still folder 31's. `pool.py`, `gauges.py`, `surge.py`, `season.py`, `money.py` and their `.txt`. The demo uses the new rule in one tab, "One promise, 32 lines"; the others run folder 31's.
