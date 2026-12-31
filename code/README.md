# Sandhya code

## Start here, 5 minutes
1. Open `../demo.html` in a browser. It works offline.
2. Run the demo check. It needs only Python 3:
   `python3 quick_check.py`
3. Run the controller on one shortage evening, with and without a battery failure. It needs only a C++17 compiler:
   `c++ -std=c++17 -I controller controller_check.cpp -o check && ./check`
4. Read the rule for a shortage, 20 lines: `simulator/promise_together/controller/shortage/policy.hpp`.

These checks use saved or invented inputs. They show that the rules run and that the demo adds up. They do not repeat the full simulation, which needs the files listed at the end.

## Where each claim comes from
| Claim | Output file | Script |
|---|---|---|
| Dark hours, all shortage sizes, costs, battery comparison | `demo/fair.txt` | `demo/fair.py` |
| One crowded line: energy over the limit, promises missed | `demo/fair_line.txt` | `demo/fair_line.py` |
| 32 lines share one promise | `simulator/promise_together/pool_final.txt` | `simulator/promise_together/pool.py` |
| The same, written again as a second program | `simulator/audit/second.txt`, `second_packs.txt` | `simulator/audit/second.py`, `second_packs.py` |
| One failed machine, late or frozen meter | `simulator/ideas_tested/faults.txt` | `simulator/ideas_tested/faults.py` |
| Failures do not depend on the pump size | `simulator/pumps_22kw/pumps_matter.txt` | `simulator/pumps_22kw/pumps_matter.py` |
| Sudden early need, 84% to 92% missed | `simulator/ideas_tested/part1.txt`, `how_often.txt` | `simulator/ideas_tested/part1.py`, `how_often.py` |
| Energy gauges that read wrong, and the learner | `simulator/promise_together/gauges_final.txt` | `simulator/promise_together/gauges.py` |
| Forecast error, 349 against 457 kW | `simulator/checks/forecast.txt` | `simulator/checks/forecast.py` |
| AI adds 3.6 kW | `simulator/models/intervals.txt` | `simulator/models/intervals.py` |
| Failed test on unseen evenings, 11.1% | `simulator/first_unseen_test/sealed-test.txt` | `simulator/first_unseen_test/test.py` |
| Final checks of the present controller | `simulator/small_hubs/final.txt` | `simulator/small_hubs/final.py` |
| Pump timers' break-even, 14 MWh to midday, fees | `simulator/checks/costs.txt` | `simulator/checks/costs.py` |
| Cutting streets in turn; 25 MW of batteries | `simulator/pumps_22kw/season.txt`, `hundred.txt` | the same names, `.py` |

## Two pump sizes in these files
The present results count **22 kW** of pumps on a line: only those that fill tanks. Until 31 December we counted 34 kW, all the city's pumps. `demo/fair.txt`, `demo/fair_line.txt`, `demo/export.txt` and `simulator/pumps_22kw/` use 22 kW. Files in `simulator/audit/`, `ideas_tested/`, `promise_together/`, `small_hubs/` and `meter_fix/` were made with 34 kW, and older ones with 62 or 288 kW. The controller was not changed or tuned again. In the older cost files, "INR ... per dark hour saved" was 12 times too low. `simulator/pumps_22kw/money.txt` has the right figures.

## The controller
- `controller/policy.hpp`: line mode, for evenings without a state-wide shortage. Its earlier versions and their tests are in `simulator/meter_fix/` (30 December) and `simulator/small_hubs/` (31 December).
- `demo/shortage/policy.hpp`: shortage mode, one line alone. The demo's first two tabs use these two files.
- `simulator/promise_together/controller/shortage/policy.hpp`: shortage mode when 32 lines promise together. The demo's third tab uses it.
- `simulator/promise_together/controller/gauge.hpp`: the learner that corrects energy gauges. It is not in the demo.
- `controller/reader.hpp`: the model that learns when drivers swap packs.

The power rule for shortages has no settings. The rule that protects drivers on small hubs has two: 16 packs, and 3 packs ready in the morning.

## Small differences between files
- Full kit, main case: 23.9 dark hours in `demo/fair.txt`, 23.8 in `simulator/pumps_22kw/`. The two use different random draws.
- The main results count each line's own figure. With one figure for 32 lines they are 25.7 (typical) and 24.0 (full kit): `simulator/pumps_22kw/season.txt`.
- Battery comparison: `demo/fair.txt` leaves out charging and losses (16.3 hours with support). `simulator/pumps_22kw/money.txt` counts them (17.5).
- The 32-line figure needs every line switched on. With 24 on, the margin is 9.7%: `simulator/promise_together/pool_final.txt`.

## Known faults and failed marks
- `simulator/promise_together/pool_final.txt` ends "MARKS: FAILED": in line mode the margin is above our 10% limit. In shortage mode it passes.
- `simulator/meter_fix/PLAN.md`: one mark on meter errors was loosened after a first try, and says so.
- A typical line failed four marks in the final checks. See `simulator/small_hubs/README.md` and the write-up's last table.
- `simulator/final.txt` is an earlier controller with 288 kW of pumps. Its line "Without the five known Mathura evenings" has a fault: the right figures are 2.61% to 1.06%.
- `honest_season.txt`, `honest_combo.txt` and `self_audit.txt` show what we got wrong before. They were not rerun after later changes.

## Names of our working folders
Scripts and notes mention folders by number. 20 = `first_unseen_test`, 22 = `models`, 27 = `demo`, 29 = `meter_fix`, 31 = `small_hubs`, 32 = `ideas_tested`, 33 = `promise_together`, 34 = `audit`, 36 = `pumps_22kw` and `checks`. `PROJECT` stands for the main folder.

## Not included
- The home meter data (CEEW, Bareilly and Mathura) and the six Bangladesh lines. We have not confirmed the CEEW licence, so we do not pass the data on.
- The trained models and the saved arrays the tests read. The scripts that made them are in `simulator/models/`.
- So the full tests cannot be rerun from this folder alone.
