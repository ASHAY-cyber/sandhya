# Plan: which of review 30's changes, faults and ideas hold up?
31 December 2026, written before the runs below, after reading the review and counting real early surges (`how_often.py`). [Folder 30](<../30 Surprise surge replay/README.md>) is an outside review. Its text is treated as claims to check.

Controllers: folder 31's frozen line and shortage rules. Pumps 34 kW. Settings are chosen on earlier dates (draws 200 to 211), then run once on later dates (draws 1600 to 1611). All dates were studied before: checks, not blind tests.

## Part 1. Its changes and faults
1. **Rerun its own code** (`replay.sh`) and compare every table.
2. **Repeat its main result with our own code**, no line copied: a 129.99 kW need from 18:00 to 19:00 on every later evening, then real demand. Same if misses agree within 5 points and promised power within 3 kW.
3. **Its energy bound**, worked out again from our own run with the simplest safe assumption: packs are never fewer than on an ordinary evening. Confirmed if the bound still falls below the power required.
4. **Is the smaller promise worth it?** If a surge comes on a share p of evenings, misses are (1-p) x ordinary + p x surge. At what p does today's rule go over 5%? Compare with how often real records show such a need.

## Part 2. Its four ideas
**A. Two prices: a firm figure at 17:45, a top-up later.** Our version, for state-wide shortages, where it could save dark hours: the 17:45 promise stays. Just before 19:00 and again before 20:00 the controller tells the utility what it can now hold for that hour: a share `a` of what batteries, towers and coolers can hold evenly to 21:00, and a share `b` of what the packs can. The utility then cuts fewer lines. Earlier we claimed an 18:45 update that was never built and would have been missed every evening (F112), so this one must be tested as code.
*Works if*, on later dates, in both places and both kits: the update is missed on under 5% of evenings; and in Uttar Pradesh dark hours fall by at least 0.2 with either kit; and the utility needs no more emergency cuts within the hour than now. Choice on earlier dates: the largest average update with a miss rate of at most 4%.

**B. Shared battery across lines.** Six Bangladesh lines have records on the same dates; Uttar Pradesh lines mostly share one record, so they cannot show anything. One 50 kW, 94 kWh battery per line against the same batteries shared, with perfect use in both cases, and links of 25, 50, 100 kW or no limit. In a state-wide shortage: count a battery on a cut line as still usable elsewhere (upper limit).
*Promising if* sharing over 50 kW links removes at least 20% more overload energy than separate batteries, or saves at least 0.2 dark hours. Perfect use favours the idea, so a fail is final and a pass is only "worth an electrical study".

**C. A warning of an early surge.** (i) Does tonight's 17:45 forecast already warn of a real early need of 20 kW or more? Report hits and false alarms on real evenings. (ii) If a warning system had hit rate s and false alarm rate f, and a warned evening got the smaller promise, for which s, f and p is it under 5% missed at no less average power than folder 22's AI?
*Works today if* the forecast catches at least half of early surges with under 5% false alarms, and using it lowers stressed misses with at most 1% less power on all evenings.

**D. A counterexample for every promise.** Break one thing at a time on every evening, then pairs, and find the fewest faults that make the promise fail on over half of evenings: battery trip, tower and cooler trip, half the packs withdrawn, stores 10% emptier than they report, meter late by 3 or 15 minutes, meter frozen from 19:00, meter drifting by 5 or 20 kW over the evening. Meter faults only matter in line mode. This also covers three things folder 29 left untested: drift, delay and lost readings.
*A promise survives a fault if* under 5% are missed. Then test the obvious cure: promise only what is left after losing the largest store. Report its cost.

## What gets adopted
Only an idea that passes its marks on later dates and needs no new equipment or household action. The rest is recorded as failed or not proven.

## Part 3, added after seeing the fault results, before running it
The search found that a gauge reading 5% high breaks a typical line's shortage promise on 99 to 100% of evenings, because the promise equals everything the stores claim to hold. Holding a whole store spare cures it but costs about half the promise.
**Cheaper cure: a small margin.** Promise at most m x what batteries, towers and coolers show, plus 1.4 kW a lent pack. Nothing is held back in the evening itself: whatever is really there is still given. Same m in both modes, tried at 1, 0.97, 0.95, 0.93, 0.9 and 0.85.
*Choice* on earlier dates (draws 200 to 211): the largest m with at most 4% missed in all eight cases (two kits, two places, two modes) when gauges read 5% high. If line mode cannot reach that, choose on shortage mode alone and say so.
*Adopt for a mode if*, on later dates with new draws (1700 to 1711): under 5% missed with gauges 5% high in all four cases; delivered power over the two hours within 0.5% of now; and in shortage mode dark hours rise by at most 0.2 in Uttar Pradesh with either kit. For line mode also: credited power at most 1% lower. A 10% error is reported, not required. That real gauges err by 5% is our assumption.

## Part 4, added after Part 3 failed on earlier dates, before running it
**Part 3 failed.** No margin from 1 to 0.85 worked: a smaller promise does not help if the evening is still spent at the pace the wrong gauge suggests. The stores run dry in the last quarter-hour. Part 3's final run was therefore never made. Line mode is unchanged by any margin tried, so this part is for shortage mode only.
**Revised rule.** The same m in the promise and in the spending: at 19:00 spend as if m of the shown energy were there, rising evenly to all of it in the last quarter-hour. The time left is counted by the controller's own readings, not in whole quarter-hours. m tried at 1, 0.97, 0.95, 0.93, 0.9, 0.87 and 0.85.
*Choice and marks* are those of Part 3 for shortage mode, new draws 1700 to 1711, later dates, run once. A second error type is reported too: the gauge reads high by 5% of a full store all evening, not in proportion.
