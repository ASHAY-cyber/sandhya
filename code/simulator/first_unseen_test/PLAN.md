# Locked test on Indian evenings
Written 27 December 2026, before any plan was scored on this data. Only coverage, noise and monthly averages had been looked at.

## What is tested
The recommended design, unchanged: the simple planner promises at most **90%** of the evening's estimated capacity, and the small AI pack reader decides how many rickshaw packs to lend. Settings come from folder 16, the 90% from folder 17's sweep. Nothing is tuned here. The simulator is the critic's corrected one in folder 17, imported as it is.

## Evenings
CEEW smart meters, 46 homes in Bareilly and 38 in Mathura, Uttar Pradesh. Mean load per powered home, scaled to the 4,800-home line in the same way as the Bangladesh feeders (usual evening load of the past 28 days).

| | Bareilly | Mathura |
|---|---|---|
| History, sets the line limit and fills the memories: before May 2020 | 265 | 271 |
| **Scored once: from May 2020** | **492** | **176** |
| of them April to June | 142 | 19 |

The line limit is the 80th percentile of evening peaks in the history only. Twelve new draws of equipment luck and drivers (200 to 211), used nowhere else. The pack reader starts with no practice weights.

## Marks
Cities count equally. Intervals are 95%, redrawing whole weeks for both cities together.

0. **Is the line under strain?** With no equipment it goes over its limit on at least 10% of evenings. If not, the evenings were easy and a pass means little.
1. **The promise holds:** missed on at most 10% of evenings, and at most 15% at the interval's upper end.
2. **The limit is needed:** misses are at least 30 points lower than for the same reader with no limit, interval below zero.
3. **The pack reader earns its place:** against recent counts with the same 90% limit, at least 2 kW more, interval above zero; misses at most 1 point worse at the upper end; at most 0.5% of drivers refused.
4. **No extra harm to the line:** overloaded evenings at most 0.5 points worse than recent counts at the upper end.

If mark 1 fails, the 90% limit is not ready for Indian evenings. If mark 3 fails, use recent counts instead.

## Side checks, no marks
- Each city alone, and April to June alone.
- Both cities' homes together as one line, at least 40 homes at a time: less noise.
- One fixed scale for the whole period, so summers stay far heavier than winters, as on a real line.

## Limits known now
- Homes only: no shops, no pumps, no rickshaw charging in the meters. The simulator still assumes 288 kW of pumps to rest.
- Few homes, so load jumps about 12% between quarter-hours, much more than 4,800 homes would. This makes the test harder than reality.
- May 2020 to 2021 is the pandemic. Mathura has almost no April to June.
- **Only the demand is new and real.** Drivers, packs, partners and breakdowns are still invented, so mark 3 mostly repeats an invented result.
