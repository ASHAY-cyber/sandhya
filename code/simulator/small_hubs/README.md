# Sandhya | Refused battery swaps, fixed for small hubs
31 December 2026. On a typical line the swap hub has 4 spare packs for 6 rickshaw drivers. About 1% of drivers who asked for a swap were refused one. Our mark is 0.5%.

**Result: refusals fall from about 1% to about 0.3%, and the full kit does not change at all. One of the four groups failed our mark in the final check.** Later dates, typical line, line mode and shortage mode alike:

| Drivers refused | Before | Final check, 12 draws | Longer run, 200 draws (95% range) |
|---|---:|---:|---:|
| Uttar Pradesh, all evenings | 1.13% | 0.32% | 0.29% (0.26 to 0.31) |
| Uttar Pradesh, stressed | 0.89% | 0.40% | 0.37% (0.32 to 0.43) |
| Bangladesh, all evenings | 0.97% | 0.28% | 0.28% (0.27 to 0.29) |
| Bangladesh, stressed | 1.04% | **0.67%, failed** | 0.41% (0.36 to 0.46) |

The longer run was decided after the fail. It suggests the true simulated rate is under 0.5%, but the fail stands. In 3 of 16 blocks of 12 draws this group is over 0.5% by chance.

## The cause
1. **Lending, the larger part.** The pack reader keeps the swaps it expects plus a small margin. That works for 64 drivers. With 6 it is often one pack short.
2. **Mornings.** The hub did not charge from 06:00 to 09:00, so a pack handed in empty at 06:30 was no use until late morning.

## The change
- With 16 packs or fewer ready at 17:45, keep one more than the reader says. Every hub up to that size broke the mark before; 20 packs and more did not ([sizes](sizes.txt)).
- From 06:00 to 09:00, charge while fewer than 3 packs are at 80%.

## What it costs, typical line, later dates
- Average promised power delivered in line mode falls by 1.6 to 1.8 kW, from 47 to 45 in Uttar Pradesh and 51 to 49 in Bangladesh.
- Promises missed on stressed evenings (draws 1000 to 1011): 1.1% to 1.5% in Uttar Pradesh, 3.2% to 3.3% in Bangladesh.
- Stressed Uttar Pradesh runs pushed more than 10 kWh further over the limit: 9.2% to 14.3%. The average energy over the limit rises by only 1 to 2 kWh.
- Dark hours stay 25.2 (14% less).
- **Two ordinary marks now fail:** it delivers slightly less than folder 22's AI (up to 0.6 kW), and slightly more evenings go over the limit (up to 0.07 points). We put drivers first, as the plan said.

The 20 W meter error still adds at most 0.39 kWh in any run ([check](check_frozen.txt)). A 5 kW error through a two-hour surge still fails, at 17.0 kWh.

## Better, if a little equipment is allowed
A fifth pack and charger for the same 6 drivers, with the new rule, brings refusals to 0.05 to 0.08% and the promised power back to what it was ([more_draws.txt](more_draws.txt), earlier dates only). At our own assumed prices that is about INR 0.8 lakh. We did not put it in the design. A pilot should.

## What this does not show
- Drivers are invented. So are their hours and habits.
- These dates have been studied many times: a check, not a blind test.
- Single lines can still pass 0.5% on stressed evenings in a short run. Over 200 draws the worst line is 0.48%.
- The morning charging load, at most 8 kW, is not modelled. It would be bought at a dearer hour than midday.

## Files
[PLAN.md](PLAN.md): marks, choice and mistakes in order. `diagnose.py`, `sizes.py`, `practise.py`, `more_draws.py`: earlier dates. [final.txt](final.txt): the final check. `final_1000.txt`: the draws the submission uses. [long_run.txt](long_run.txt): 200 draws. `frozen/`: the controllers in the submission. `morning.py`: the one change to the simulator.
