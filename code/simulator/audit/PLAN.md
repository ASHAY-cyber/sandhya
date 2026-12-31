# Plan: is the group figure real, and what would 100 times take?
31 December 2026, written before any run below. The group rule, margin formula and controller of folder 33 are frozen and are **not changed here**. Whatever comes out is reported.

## Ways folder 33 could have flattered itself (found by reading `pool.py`)
1. **Repeated groups.** On 316 of 492 later dates Uttar Pradesh has one line, and 32 draws make one group. The "40 random groups" were that group reshuffled. The 0.2% has far fewer separate trials behind it than it seems.
2. **Stops that stop nothing.** The forced stop sometimes hit a machine that was already out (about 5%).
3. **The margin formula knows the simulator's own failure odds.** Real odds are unknown.
4. **Unlike with like.** "97% against 0.2%" compares a failure in one line with a failure somewhere in 32.
5. No error ranges were given, and only one program was used.

## A. Audit
- **More draws, no reuse:** 320 new draws (4000 to 4319), later dates, shortage mode, both kits and places. Each date is split into separate groups of 32; no line-draw is used twice on a date. The forced stop always hits a working machine. Stops: battery or towers and coolers at 18:45, 19:00, 20:00, 20:45. The worst of the eight counts.
- **Fair comparison on the same groups, evenings and stops:** (a) the old rule, each line's figure simply summed; (b) old rule with the new margin; (c) new rule without margin; (d) the new rule with margin.
- **Ranges:** 95%, resampling whole calendar weeks 4,000 times.
- **Second program:** the typical line written again from nothing, without the simulator, plus the exact probability by counting. Both must agree with the simulator within its error range.
- **Energy check:** no line may deliver more than its stores held.
- **Wrong odds:** failures 2, 4 and 8 times as common as the margin assumes; and a shared fault that stops half of all batteries on 1 evening in 100. Then the same with odds learned from the group's own count of stops.

**The claim "100 times fewer missed promises when a machine stops" may be made only if** the lower end of the 95% range of (a) / (d) is above 100 in all four cases. For the denominator, zero misses count as the upper limit of its range, never as zero.

## B. 100 times fewer dark hours
Folder 33 showed that the *saving* cannot grow 100 times. This asks something else: what takes 29.3 dark hours to 0.29?
- Design: pump timers, one figure for the group, and grid batteries at the substation in 1 MW, 2 MWh blocks. Every block can fail, with the same odds as our battery, one by one. 12% charging loss.
- The number of blocks is chosen on 150 seasons and checked on 150 others.
- Tried also with whole-line and street cuts, without pump timers, and with the typical kit.
- **Harder cases, not used for the choice:** shortages of 10 to 40% (average 25%), 35% every time, and three hours long.
- Cost with and without government support. How much of it is our work and how much is simply buying batteries is stated.

## C. Demo
A new tab with 32 lines on one evening. Every number comes from saved simulator runs; lines act alone, so any set of stops is an exact sum. The evening is fixed by rule, not picked: the first later April to June date in Bareilly, draws 4000 to 4031. The user can also break enough machines to make it fail. The page's sums are checked against the raw runs.

## Added after the first run of part B (31 December)
- The first search started from a rough guess and could skip smaller batteries that also reach the goal, so it overstated the cost (`hundred_first.txt`). It now tries every size from 8 blocks up, all 150 seasons.
- The first design reached 100 times only for the exact shortage it was sized for. A second, **tough** design is added: one size that must reach 100 times on average need 10 to 40%, on 35% every time, and on three-hour shortages, all at once. This was added after seeing the result, so it is a sizing sum and not a test we could have failed.
