# Locked test on Indian evenings
27 December 2026. The recommended design, unchanged, on 668 evenings it had never seen: homes in Bareilly and Mathura, Uttar Pradesh, from May 2020. [Plan and marks](PLAN.md), written and locked first. [Full output](sealed-test.txt).

## Result: three marks passed, the main one narrowly failed

| Mark | Needed | Got | |
|---|---|---|---|
| 0. The line is under strain | over its limit on 10% of evenings with no equipment | 26.6% | Pass |
| **1. The promise holds** | **missed on at most 10% of evenings, upper end 15%** | **11.1% (7.7 to 14.7)** | **Fail** |
| 2. The limit is needed | at least 30 points fewer misses | 61 fewer (54 to 67) | Pass |
| 3. The pack reader earns its place | at least 2 kW more, no more misses, at most 0.5% refused | +3.9 kW (3.7 to 4.1), 2.5 points fewer misses, 0.08% refused | Pass |
| 4. No extra harm to the line | at most 0.5 points more overloads | 0.3 points fewer | Pass |

| Version | Average kW kept | Evenings missed | Overloaded evenings |
|---|---|---|---|
| Simple planner, no limit | 232.7 | 75.6% | 18.4% |
| Simple planner, 90% limit | 225.2 | 13.6% | 17.8% |
| **Pack reader, 90% limit** | **229.1** | **11.1%** | **17.4%** |
| Pack reader, 79% limit | 204.5 | 6.0% | 15.8% |

**In plain words:** the design travels to India almost unchanged in power (229 kW against 226 in Bangladesh), but the promise breaks on about 1 evening in 9, not 1 in 13.

## Why promises broke
[after.py](after.py), written after the result, so it explains and proves nothing ([output](after.txt)).

- **Surprise breakdowns: 4.5 of the 11.1 points.** Losing one battery costs more than the 10% kept back.
- **The line itself over its limit: 6.4 points.** Relieving it uses up the energy that was promised.
- With neither, misses fall to 0.3%. Drivers and packs are not the problem.
- A lower limit helps: 85% gives 9.4% missed for 218.5 kW, 80% gives 6.3% for 206.9 kW. **These were seen after the result**, so a new limit needs new evenings before it can be claimed.

## The bigger warning: hot evenings
The line still goes over its limit on 17% of evenings, and on 35% from April to June. On evenings when it would go over with no equipment, the middle one in Bareilly is 467 kW over, and the worst tenth more than 1,190 kW. The whole kit can give about 314 kW, plus the pumps. When one fixed scale keeps summers as heavy as they really are, overloads reach 34% of evenings. **The kit can keep most promises to the state. It cannot rescue a line that is too small for summer.**

## What this does not show
- **Only the demand is real.** Drivers, packs, partners, breakdowns and the 288 kW of pumps are still invented, so mark 3 mostly repeats an invented result.
- **Few homes.** Load jumps about 12% between quarter-hours; 4,800 homes would be much smoother, so forecasting is harder here than on a real line. With both cities joined into one line, misses were 8.0%, but over fewer and different evenings.
- Homes only, no shops. The pandemic covers the test period. Mathura has only 19 evenings from April to June.
- The line limits are ours, not a utility's.
- These evenings are now used. The next proof needs new ones, ideally a real 11 kV line from CSPDCL.

## Data
[CEEW smart meters](https://doi.org/10.7910/DVN/GOCHJH), downloaded with the user's permission from a [Kaggle copy](https://www.kaggle.com/datasets/pythonafroz/electricity-smart-meter-data-from-india) listed as CC0. The licence has not been checked at the source, which is closed until the week of 4 January 2027: check it before publishing anything built on it.

The Godishala substation workbook was **not** obtained. Its site asks for proof of being human, which was not worked around. It can be downloaded by hand from [Mendeley Data](https://data.mendeley.com/datasets/tj54nv46hj).

## Files
- `prepare.py` builds the evenings from `data/`. `test.py selfcheck` scores the old Bangladesh evenings and matches folder 19 to every printed digit ([selfcheck.txt](selfcheck.txt)). `test.py sealed` refuses to run twice.
- `FROZEN.sha256` holds the fingerprints taken before the run.
