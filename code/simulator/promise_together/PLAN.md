# Plan: one failed machine, and the ideas that failed in folder 32
31 December 2026, written after `maths.py` and before every run below. Controllers: folder 31, unchanged. Pumps 34 kW. All dates studied before: checks, not blind tests. Anything chosen is chosen on earlier dates (draws 3000 to 3031) and run once on later dates (3400 to 3431).

## 1. Promise together
Each line works out its own figure and acts alone, exactly as now. The utility gets **one figure for the group**: the sum, less a margin. A shortage is shared by all lines anyway, so what counts is the sum. One machine is half of a line but about 1.6% of 32 lines.
**Margin, by formula, not tuned:** the loss that is exceeded on 1% of evenings, if every machine stops by surprise with the simulator's own odds (1.25%) and one more, the largest, stops for certain. It depends on the number of lines and their machines.
A group misses if in any of the eight quarter-hours the sum delivered is under the group's figure.
*Works if*, on later dates, both kits, both places, 32 lines and also 24 (when 8 are switched off):
1. missed under 1% in shortage mode; under 5% on stressed evenings in line mode;
2. with one more machine stopping in the group on every evening (battery or towers and coolers, at 18:45, 19:00, 20:00 or 20:45, the worst case counts): under 1% in shortage mode, under 5% in line mode;
3. the group's figure is at most 10% below the sum promised now.
Also reported: 2, 4, 8 and 16 lines; how many stops it takes to break 5%; every battery stopping at once (a fault they share); an unannounced early surge on 1, 4, 8 or all lines.
**What this does not do:** a line on its own is no safer, and the power delivered does not change.

## 2. Gauges that read wrong
A small local estimator for each store: compare the energy that came out, by the inverter's own meter, with the fall the gauge showed, and learn the correction. Gauge errors: each store its own constant error, up to 10% either way; or all 5% high; or all 10% high; the inverter meter up to 1% wrong; readings rounded to 1%.
*Works if* after 15 evenings the group misses under 1% in shortage mode in all of these, with the same margin.

## 3. The ideas, reworked
- **Top-up.** Group figure for the coming hour at 19:00 and 20:00, from what the stores can hold. *Works if* missed under 1%, dark hours fall by at least 0.2 with either kit in Uttar Pradesh, and late cuts do not rise.
- **Shared battery, by place, not wires.** Put it at the substation, before the lines split. Then it keeps working when some lines are switched off. It stops guarding a single line. *Works if* dark hours fall by at least 0.2 on a typical line.
- **Cut streets, not lines.** The utility switches off single streets (24 on a line), taken in turn, so a line with machines never goes fully off and its power is not lost. The same finer switching is given to the case without Sandhya. *Works if* the saving against that fairer case is larger than 14%, and dark hours on a typical line fall by at least 1.
- **Early warning.** Not reworked: a group covers a surge on a few lines, see 1.

## 4. The same money
For the yearly money of a typical line, which mix gives the fewest dark hours? Pump timers, the present kit, one controller per substation instead of per line, and a grid battery with our controller, with the same chance of failure and 12% charging loss. Prices as in `fair.py`. This is arithmetic on assumed prices, not a test.

## Change 1, after the first try on earlier dates (`pool_dev.txt`), before the second
The first try failed its marks on a typical line, for two reasons found in the traces.
- **Shortage mode:** when one machine stops, the line spends its other store faster to reach the old figure, and that store is empty before 21:00. In a group this is wrong. *New rule:* each store always spends evenly to 21:00, timed by the controller's own readings. A line's own figure is topped up only while the stores can really hold it.
- **The margin** assumed that a stop always costs the machine's full power. In line mode a typical line promises about half of what it holds, so it often costs nothing. *New formula:* each line also reports what it would fall short by if its larger machine stopped (its figure, less what its other store and 70% of its lent packs can hold). Margin = (k + 1) x the largest such shortfall in the group, where k is the number of surprise stops exceeded on at most 1% of evenings. For 32 lines k is 3.
Marks are unchanged. If this fails on earlier dates it will be reported, not changed again before the final run.

## Decided before the final run
Shortage mode passes every mark on earlier dates with Change 1. **In line mode the new margin formula fails** (up to 29% missed on stressed evenings with one more stop): after a stop the line also spends its other store on its own overload. No third formula is tried. Line mode uses the first one, in which every stop costs the larger machine's full power. On earlier dates that kept misses within the marks but cost a typical line 14 to 19%, so **mark 3 is expected to fail there** and will be reported as failed. Shortage mode is the one that decides dark hours.
