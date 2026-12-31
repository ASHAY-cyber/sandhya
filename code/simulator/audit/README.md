# Audit of the group promise, and what 100 times takes
31 December 2026. [Plan and rules](PLAN.md), written before the first run; one addition after it is marked there. Nothing in folder 33's rule or margin was changed.

## A. Is the group promise real?
**On a typical line, yes. With the full kit it works, but our rule gets no credit for it.** One extra machine stops in every group of 32; worst of eight kinds of stop; 95% ranges over weeks ([audit.txt](audit.txt)):

| Promise missed | Typical, Uttar Pradesh | Typical, Bangladesh | Full kit, both |
|---|---|---|---|
| (a) Lines' figures simply added, old rule | 100% | 99.3% | **0%** |
| (b) Old rule, new margin | 2.9% | 2.1% | 0% |
| (c) New rule, no margin | 91% | 90% | 0% |
| **(d) New rule and margin** | **0.12% (0.05 to 0.21)** | **0.22% (0.15 to 0.29)** | 0% |
| Separate groups | 6,680 | 22,710 | the same |

- **The claim "100 times fewer missed promises" is not allowed** under the rule we wrote first: it had to hold in all four cases. On a typical line it is 820 and 450 times (cautious lower end 474 and 337). With the full kit adding the figures already misses nothing: 42 packs a line give far more than was promised.
- **Folder 33's weak points:** many of its "random groups" were one group reshuffled, and some forced stops hit machines that were already out. With both corrected, its "at most 0.2%" becomes 0.12% and 0.22%.
- **No future knowledge:** the pack count in the margin is taken at 17:45, the moment of the promise. No line gives more energy than its stores held.
- **A second program**, written from nothing ([second.txt](second.txt)): 0.8% without packs, in line with counting by hand (0.81%). With packs 0.23% and 0.21% ([second_packs.txt](second_packs.txt)). Uttar Pradesh is just above the simulator's range, Bangladesh inside it. So on a typical line the few packs matter: without them expect about 0.8%.
- **It depends on the failure odds.** In the second program, without packs: failures twice as common 7% missed, four times 39%, eight times 89%. Raising the margin to 11%, 18% and 29% brings it back under 0.5%. If half of all batteries stop together on 1 evening in 100: 1.8%.

Not covered: dates were studied before, and failures are invented. With 320 draws, some draws of different lines share the same rickshaw drivers; machine failures do not.

## B. 100 times fewer dark hours
Folder 33 said 100 times is impossible. That is true for the *saving* (ceiling 7.1 times). It is not true for *how many dark hours are left*. **It can be done, by buying many batteries, not by our kit** ([hundred.txt](hundred.txt)). 32 lines, 153,600 homes, Uttar Pradesh:

| Design | Dark hours left of 29.4 | A home each month, with / without support |
|---|---|---|
| Batteries alone, 25 MW, 50 MWh | 0.08 | INR 37 / 65 |
| Pump timers and 24 MW | 0.07 | INR 37 / 64 |
| Typical line kit and 20 MW, cutting streets | 0.11 | INR 48 / 70 |
| Tough design: pump timers and 35 MW, 70 MWh | 0.06 | INR 54 / 92 |

- **The smaller designs are fragile.** They fit one exact shortage. If the need varies from 10 to 40%, is 35% each time, or lasts three hours, they reach only 3 to 8 times.
- **The tough design** passes all three (0.06 of 29.4, 0.01 of 40.4, 0.39 of 42.3). It was sized on those cases, so this is a sizing sum, not a test.
- **Our part is small:** pump timers save 1 MW of 25. The typical kit saves 4 to 5 MW but costs more than the batteries it replaces.
- Assumes one battery block fails like our small one, no shared faults, room at the substations, enough power to charge 50 to 70 MWh after midnight, and that the utility knows how deep and long the shortage is. Prices as in folder 33.
- The search for the size was rewritten because it could have skipped smaller sizes. It gave the same sizes.

## C. The demo
New tab "One promise, 32 lines" in `27 Demo/demo.html`. The evening is fixed by rule, not picked. [check_demo.py](check_demo.py) reads the numbers out of the finished page and compares them with fresh runs: equal to 1 watt. On that evening a typical group survives any 3 random extra stops we tried, and fails 13% of the time with 4, 80% with 5.

## Slips on the way
`group.py` first pointed at the wrong folder because of a shared name; it stopped with an error and wrote nothing. The first energy check of the page failed by 0.0009 kWh: rounding to 1 watt. The unrounded runs pass.
