# Plan and pass marks, written before any fix was tried
31 December 2026. Goal: bring refused battery swaps on a typical line under our 0.5% mark. Folders 22 to 30 stay unchanged, except one correction in folder 29 (last section).

## What diagnose.py showed first (earlier dates, draws 200 to 211, pumps 34 kW)
A typical line's hub has 4 spare packs for 6 drivers. Drivers refused, out of those who asked:

| | Now | If no pack is ever lent |
|---|---:|---:|
| Uttar Pradesh, all evenings / stressed | 1.02% / 1.48% | 0.44% / 0.49% |
| Bangladesh, all evenings / stressed | 0.99% / 1.36% | 0.35% / 0.50% |

1. **Lending is the larger part.** The pack reader keeps the expected number of swaps plus half a standard deviation. With 64 drivers that is a safe margin. With 6 it is often one pack short.
2. **Mornings are the other part.** 0.2 to 0.4 points come before 17:45, when nothing is lent. The hub does not charge from 06:00 to 09:00, so an empty pack handed in at 06:30 is no use to anyone until late morning.
3. Refusing to lend is therefore not enough by itself: it only just reaches 0.5%.

The full kit (42 packs, 64 drivers) is at 0.07 to 0.27% and passes.

## Changes to try
- **Lending on a small hub** (few packs ready at 17:45): as now; keep one more pack than the reader says; lend none.
- **Morning charging:** as now; or charge from 06:00 to 09:00 when fewer than 2, 3 or 4 packs on the shelf are at 80% or more.
- **A fifth pack and charger**, reported beside these with its cost. Chosen only if no change to the rules passes, because it is more equipment.

"Small hub" is set by a sweep over hub sizes with today's rule: the sizes where refusals go over 0.5%.

## Marks
Reference = folder 22's AI with today's lending. Both places, all and stressed evenings, line mode and shortage mode.
1. **Refused at most 0.5%** in every one of those groups, average of lines, in both draw sets (200 to 211 and 300 to 311). The worst single line is reported beside it, not marked.
2. **The full kit does not change at all**: every number identical.
3. Folder 24's ordinary marks on the typical line: missed below 5%, promises on 95%, overload no more often than the reference, extra energy at most 1% higher, kW at least 95% (stressed) and 100% (all) of the reference.
4. 20 W meter error adds at most 1 kWh in any single run, typical line, same surges as folder 29.

**Choosing:** among settings that pass all marks, the one with the highest average kW in line mode. If two are within 0.2 kW, the simpler one (fewer changed rules, then the smaller shelf number).
**If none passes everything:** mark 1 comes first, because a refused driver loses income and never agreed to that. Among settings that pass marks 1, 2 and 4, take the highest kW, and report what failed.

**Then once on later dates** with the choice frozen, draws 1500 to 1511, and draws 1000 to 1011 to refresh the submission. These dates have been studied many times: a check, not a blind test. If mark 1 fails there, the submission says so.

## Not modelled
The load of charging from 06:00 to 09:00. It is at most 8 kW on a line of about 3,000 kW, outside the evening, but at a dearer tariff than solar hours.

## A mistake found in folder 29 on the way
Its `rig.py` reuses compiled simulators and did not include the kit in the key. A script that ran both kits in one go used the 42-pack simulator for the 4-pack line. Only `extra.py` did that. Its typical-line rows were wrong: at 113 and 130 kW the energy over the limit is 11 and 28 kWh, not 3 and 6, and the old controller missed 4% there, not 38 and 44%. The full-kit rows, which the submission quotes, are unchanged. `final.py` ran each kit in its own process and is not affected. Fixed and rerun.

## After sizes.py, before any fix was run
With today's rule every hub of 16 packs or fewer goes over 0.5% in at least one group; 20 packs or more pass everywhere. So **small hub = 16 packs or fewer ready at 17:45**. The full kit always has far more ready.

## After practise.py, before choosing
**No setting passes every mark** ([practise.txt](practise.txt)). Four pass the refusal mark: keep one more pack or lend none, each with morning charging at shelf 3 or 4. All four promise less than the reference on average (0.03 to 2.2 kW), and all four put Bangladesh lines over the limit slightly more often (by up to 0.23 points on stressed evenings). So the fallback rule applies: mark 1 first, then the highest kW. "One more kept" wins with 46.94 kW, for shelf 3 and shelf 4 alike.

The tie rule says shelf 3, but its worst group is 0.47%, which is close for so few refusals. **Added now, before running it:** both are run on 60 more draws (400 to 459). If shelf 3 stays at or under 0.5% in every group, it is chosen. If not, shelf 4 is, if it does. The same run reports the fifth pack.

## The choice, before any run on later dates
Shelf 3 stayed under 0.5% in every group over 60 more draws (worst 0.441%, [more_draws.txt](more_draws.txt)), so by the rule above it is chosen: **on a hub with 16 or fewer packs ready, keep one more pack than the reader says; from 06:00 to 09:00 charge while fewer than 3 packs are at 80%.**
The full kit is identical in every number, in both modes. Hubs of 6 to 16 packs also fall under 0.5% with the new rule.
Single lines still go above 0.5% on stressed evenings (0.54% in Bareilly, 0.55% on f3). The mark is the average of lines.
**A fifth pack does more.** With 5 packs for the same 6 drivers and the new rule, refusals are 0.05 to 0.08% and the promise is back where it was. It is not chosen here because the plan kept equipment out unless rules failed, but a pilot should buy it.
Frozen in `frozen/line` and `frozen/shortage`, fingerprints in `FROZEN.sha256`.

## After the final run
**Mark 1 failed in one of four groups.** Stressed Bangladesh evenings: 0.67%, mark 0.5% (before: 1.04%). The other three passed: 0.32%, 0.40%, 0.28%. The controller is not changed after this.
Most of the 0.67% comes from line f3, which has two stressed dates and so very few drivers asking. Whether the true rate is above 0.5% needs more draws, so `long_run.py` runs 200 new ones (2000 to 2199) on the same dates. It is a measurement decided after seeing the fail. It does not replace the fail.
`final.py` also had a script fault (an imported name replaced `A`), which only stopped its second use, `final.py 1000`. Corrected after the final run; its fingerprint was renewed.
