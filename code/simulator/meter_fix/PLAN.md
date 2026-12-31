# Plan and pass marks, written before any test
30 December 2026. Goal: remove the 20 W meter fault found in our review (folder 28). Folders 26 and 28 stay unchanged.

## The cause
In folder 26's `want()`, once the line has gone over its limit by any amount, the controller compares the power the line needs with all the power it has. If the need is higher by even 0.001 kW, it stops defending the line and saves almost everything for the promise. That is a cliff: 130.00 kW gives full power, 130.01 kW gives almost none.

## The change
Hold back in proportion to how far the need is beyond us, not all at once.
- power given is at least `everything - gain x (need - everything - band)`, never less than folder 26 would give
- always ask for 20 W more than the reading says, so a small low reading does not cause the first tiny overload
- settings to choose on earlier dates only: `band` (0, 2, 5, 10, 26 kW), `gain` (1, 2, 4), and whether to hold back at all before 19:00

Folder 28 tried a similar rule (band 2, gain 2, no holding before 19:00) plus a second change. It failed a strict overload mark by one evening in thousands. The idea of a gradual rule is theirs.

## Marks
Reference = folder 22's AI with the same meter, evenings, drivers and breakdowns. Pumps 34 kW a line, full kit, unless said.

**Fault marks**, invented surges on earlier Uttar Pradesh dates, 18:00 to 19:00:
1. Meter wrong by 20 W (always high, low then high, or random each reading; in the steering only or in the running total too): in **every single run**, energy over the limit is at most 1 kWh more than the same controller with a perfect meter.
2. The same at every surge from 100 to 160 kW in 5 kW steps and at 129.99 and 130.01 kW, and also when the first quarter-hour really goes over the limit.
3. Meter wrong by 5 kW, same patterns: average energy over the limit at most 5 kWh above the reference with the same meter.

**Ordinary marks**, folder 24's `RULES.md`, in both places, all evenings and stressed ones: missed below 5%, promises on 95%, overload no more often than the reference, extra energy at most 1% higher, kW at least 95% and 100% of the reference, refusals at most 0.5%.

**Choosing:** of the settings that pass every fault mark, take the lowest stressed miss rate, averaged over the two places. If two are within 0.2 points, take the one with less energy over the limit.

**Then once on later dates** (Uttar Pradesh from May 2020, Bangladesh from July 2024) with the chosen setting, draws 1400 to 1411, full kit and typical line, and draws 1000 to 1011 to refresh the submission. These dates have been studied many times: a check, not a blind test. If it fails, the submission keeps the old controller and says so.

## Added after the first practice run, before choosing
The fault marks above only covered surges from 18:00 to 19:00. The cliff also exists from 19:00 to 21:00, so the same marks are applied to surges from 19:00 to 20:00, 18:00 to 20:00 and 20:00 to 21:00, and to the typical line. A setting must pass these too. Everything else is as written.

## Second attempt, written after practise2.py and before testing it
**The first attempt failed.** All 15 settings passed surges of one hour. All 15 failed surges from 18:00 to 20:00: 20 W still added up to 13 kWh in one run with the full kit and up to 16 kWh on a typical line. See `practise2.txt`. The first attempt is kept in `tried/`.

**What was left:** a second switch. Any overload at all, even 5 Wh, turned holding back on for the rest of the evening. The controller also got that fact from the simulator's true load, not from its own meter.

**The change:** the controller adds up the energy over the limit from its own readings, and holds back in proportion until that reaches `full` kWh. It never holds back before 19:00.
Settings: `band` 0 or 5 kW, `gain` 2 or 4, `full` 5, 15 or 40 kWh.

**Mark 3 is changed, and this loosens it.** As first written it compared with the reference controller, which never holds back. On long heavy surges this controller lets the line go further over on purpose, to keep the promise, even with a perfect meter. No version that does that can pass. Mark 3 now measures what the meter error does: with 5 kW error, average energy over the limit is at most 5 kWh more than **the same controller with a perfect meter**. The deliberate extra energy against the reference is reported beside it, not marked.
Marks 1 and 2, the ordinary marks and the choice rule are unchanged. Mark 1 stays 1 kWh in every single run.

## Third step, written after practise3.py and before testing it
**The second attempt fixes the 20 W fault but fails mark 3 in one place.** With gain 2, or with band 5, 20 W adds at most 0.45 kWh in any single run, at every hour and with both kits. (Band 0 with gain 4 fails mark 1: 2.71 kWh.) But on surges from 18:00 to 20:00 a 5 kW error adds 6.0 to 7.1 kWh on average with the full kit and 9.1 to 20.2 kWh on a typical line. The mark is 5.

The likely reason is the gain itself: a reading 5 kW too high makes the controller hold back 10 to 20 kW more. So one more try with gentler settings: gain 0.5 or 1, band 0 or 5, full 15 or 40. No mark changes.

**Decided now, before seeing the result:** if none of these passes every mark, the choice is made among all settings of the second attempt and this step that pass marks 1, 2 and the ordinary marks, by the same rule. Mark 3 is then reported as failed on two-hour surges, in the submission too.

## The choice, 30 December 2026, before any run on later dates
None of the 8 gentler settings passed every mark (`practise4.txt`). They lower the 5 kW damage on a typical line to between 5.3 and 9.5 kWh, still over 5, and those with gain 0.5 miss more than 5% of promises on stressed Bangladesh evenings. So the rule decided in advance applies.
Among settings that pass marks 1, 2 and the ordinary marks, the lowest stressed miss rate is 3.259% (band 5, gain 4, full 5). Five settings are within 0.2 points. The one with least energy over the limit is **band 0, gain 2, full 15**: 3.367% missed, 770.904 kWh. (Band 5, gain 4, full 40 is almost equal at 770.905.)
**Mark 3 is failed on two-hour surges:** with a meter 5 kW out, 6.0 kWh more on average with the full kit and 16.6 on a typical line.
Frozen in `frozen/policy.hpp`, one file, fingerprint in `FROZEN.sha256`.

**A mistake in the final run.** The first run of `final.py` had a script fault: all 13 jobs ran part 0, and no table was printed. Nothing was read. The script was corrected in one line, the controller was not touched, and it was run again with the same draws.

## After the final run: a departure from this plan
`final.txt` ends "NOT EVERY MARK PASSED", and this plan said a failure keeps the old controller. Two marks failed:
- mark 3 on two-hour surges, typical line: 17.0 kWh with a 5 kW error (old controller 36.1). Failed on earlier dates too, and declared above;
- refused swaps on the typical line are above 0.5%. The old controller fails this by the same amount: it comes from lending packs when there are only four, not from this rule.

**The new controller goes into the submission anyway.** The old one fails both marks as well, does worse on the first, and still has the 20 W fault. Both failures are stated in the submission.
