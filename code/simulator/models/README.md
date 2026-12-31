# Sandhya | What one battery can promise

**Use the new AI policy for a shadow pilot.** It delivered **116.86 kW** on average, 3.58 kW more than the tuned adaptive rule. It missed **3.22%** of positive commitments and overloaded the simulated line slightly less often. The trial should record offers alongside real operation before anyone relies on them.

The trade-off matters. The 90% policy in the project plan delivered 153.38 kW, but missed **16.89%** of its positive commitments on the same evenings. The new policy gives up 36.52 kW to make a more reliable offer. These figures count the battery, partners and lent packs. They exclude pump relief and displaced home charging.

## What a fixed controller delivered

Each method had the same 62 choices. We selected one per method on earlier dates, then ran it on 668 later city-evenings in Uttar Pradesh. The cities have equal weight. A single weak quarter-hour breaks the two-hour commitment. A zero offer earns zero kW.

| Controller | Delivered | Overload | Missed | Bareilly misses | Mathura misses |
|---|---:|---:|---:|---:|---:|
| Adaptive five-day profile and swap counts | 113.28 kW | 18.24% | 3.69% | 2.28% | 5.10% |
| Same profile and learned pack reader | 121.88 kW | 18.23% | 3.81% | 2.47% | 5.14% |
| Learned load forecast and pack reader | **116.86 kW** | **18.08%** | **3.22%** | **2.02%** | **4.41%** |

The full AI made offers on 98.52% of evenings. Its weakest quarter averaged 116.12 kW. Simulated swap refusals rose from 0.021% for the rule to 0.072%. The paired 95% interval for the power gain was **+2.20 to +4.87 kW**. The overload difference was −0.159 percentage points, with an interval from −0.487 to 0.000.

With 12 new equipment and driver draws on the same demand, AI gained **3.29 kW**, missed **3.22%** and overloaded on 18.26% versus 18.38% for the rule. These are observed risks. The controllers were fixed before scoring these dates.

**If only the pooled point estimate matters, the reader alone delivered the most power.** It missed more than 5% in Mathura. The full AI is the only one of the three selected settings below 5% in both cities. Mathura has only 176 evenings and its AI miss interval spans 2.00–7.57%. The full sample's 95% interval is 2.04–4.92%, but the upper end reaches about 5.00% with fresh draws and two-week blocks. On shared dates alone it crosses 5% in the fresh run. A future 5% guarantee would be premature.

## What happens at exactly equal overload risk

All three methods below have **18.1591%** aggregate overload risk, set by the 65% adaptive reference. We optimized mixtures of complete simulated histories after seeing their outcomes. This measures potential at equal risk. The weights cannot be chosen this way in real time.

| Miss limit and offer coverage | Adaptive rule | Reader only | Full AI | AI gain over rule, 95% interval |
|---|---:|---:|---:|---:|
| 4.8% and 95% across both cities | 115.87 kW | 124.17 kW | 128.66 kW | +12.79 [7.83, 15.91] kW |
| 4.8% and 95% in each city | 111.66 kW | 119.07 kW | 124.21 kW | +12.54 [4.13, 16.76] kW |

The pooled optimum missed 5.62% in Mathura. With separate city limits, the AI missed **2.71% in Bareilly, 4.80% in Mathura and 3.76% overall**. The extra advantage of forecasting load over the reader alone remains uncertain at matched risk. The stricter interval for that difference runs from −4.84 to +8.18 kW.

## What changes for summer

In April–June the selected AI missed 1.81% of commitments, yet the line still overloaded on **32.36%** of evenings. Even perfect operation of this kit leaves at least 26.54% overloaded under the assumed line limits. Only 19 of 161 summer observations are from Mathura. Test actual feeder headroom and pump availability before sizing equipment.

In the separate four-draw shortage scenario from folder 21, the revised policy delivers 408.28 kW including pump and charging relief. Simulated dark hours per home fall from 28.94 to 14.25 per season, a 50.77% reduction. The 90% policy gave 12.71 hours but missed 10.90% of summer offers. This scenario assumes all 32 lines participate. These are modeled outcomes, with no measured outage savings.

## Review the work

- [Methods and equations](METHODS.md) · [Original test plan](PLAN.md) · [Selected policies](frozen.json)
- [Fixed settings](panel.txt) · [Fresh draws](fresh.txt) · [Reader validation](reader-check.txt) · [Timing tests](timing-check.txt)
- [Matched risk](referee.txt) · [Independent cross-check](independent.txt) · [City limits](local.txt) · [Weights by city](panel-audit.csv)
- [Physical limits](floor.txt) · [Summer impact and assumed costs](impact.txt) · [Earlier Bangladesh experiment](Bangladesh/README.md)

This reuses demand previously examined in folder 20. Household readings are measured. Feeder scaling, equipment availability, swap demand, line limits and shortages are simulated. The original locked result and project plan remain unchanged.
