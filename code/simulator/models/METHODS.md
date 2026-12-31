# Reproduction and model checks

From this folder run `bash run.sh "PROJECT"`. The script creates a fresh temporary directory, compiles the C++ controller, reconstructs inputs locally, trains the forecast, reselects settings and compares five regenerated panels against the archive. It leaves the source folders and saved scores intact. For a file check only, run `sha256sum --quiet -c SHA256SUMS.txt`.

Use the project's Linux environment with folders 16, 17, 20 and 21 intact. Tested with Python 3.12.3, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0 and g++ 13.3.0. Multiprocessing assumes Linux fork. Use PYTHON to override the project interpreter. Raw meters, feature caches and executables are omitted. The NPZ panels contain simulated outcomes averaged across draws. The Bangladesh experiment is independent and has separate instructions.

## Data and timing

1. [Input audit](input-audit.txt) rebuilt the folder 20 normalized demand and both adaptive forecasts from powered households. It verified eight frozen fingerprints and eight post-cutoff perturbations. The archive uses 46 Bareilly and 38 Mathura households to represent lines of 4,800 homes. Scale and line limits are assumptions. The pre-May 2020 80th percentiles of daily peak demand give 3,872.03 and 4,146.45 kW.
2. [Features](features.py) mask every same-day slot after 17:45. The model assumes three-minute timestamps mark interval starts and readings arrive immediately. Missing days are skipped. Previous profiles use retained days, so gaps and selection for complete outcomes can bias estimates. There are 492 Bareilly and 176 Mathura observations on 492 distinct later dates, 176 shared. Mathura ends in February 2021. Bareilly continues through October 2021.
3. [Forecast](forecast.py) predicts 24 quarter-hour demand values. Its base is 55% of the previous seven retained evenings' mean and 45% of the adaptive profile. Gradient-boosted trees learn the clipped residual using calendar, recent demand, variation, changes and profile shape. Refits use prior labels only. The last fit used 536 city-days before May 2020. Profiles and pack histories continue updating. On later dates the mean absolute demand error fell from 434 to 347 kW and 445 to 373 kW respectively. See [forecast checks](forecast.txt).
4. [Timing checks](timing-check.txt) force high demand and hidden failures after the commitment, reverse the 18:45 decision and corrupt later paths. All 36 issued pledges remained unchanged while overload outcomes changed. The online C++ reader matched all 840 Python decisions and 14 refits on controlled inputs. The three-battery reader at the original 90% cap returned 229.13 kW and 11.07% misses across all evenings, reproducing the folder 20 headline. That historical denominator includes evenings without a pledge.

## Decision and dispatch

One 50 kW / 94 kWh store, an 80 kW / 160 kWh partner, 42 spare 4.6 kWh sets and 64 simulated drivers are common to all policies. Pumps on 24 streets can shift 12 kW each during the pledge, unless the simulated tank condition prevents it. A modeled home-charging profile is removed and actual simulated hub recharge added. Device failures, starting charge and drivers are paired across methods.

The adaptive rule reserves packs using the 95th percentile of recent swap counts. The [reader](reader.hpp) uses two logistic models with driver charge, active status, prior usage and estimated time left. It refits every 30 retained evenings on at most 90. It holds back the ceiling of the sum of predicted probabilities plus half the estimated standard deviation, with a fallback for limited data. This reserve is a heuristic. The 18:45 snapshot supplies training features for both prediction times, a potential mismatch worth testing with real swap logs.

For the chosen full AI, let C be the line rating, P_i and E_i the known available stationary power and energy, and L the projected number of lendable sets. For each of the last 80 retained evenings j and the first four quarter-hours t, correct today's net forecast F_t by multiplying it by the historical ratio of actual to forecast net load, clipped to [0.5, 2]. The historical denominator is at least 1 kW. Use the adaptive forecast if the ratio of the predicted late peak to the adaptive late peak is outside (0.60, 1.67).

    D_j = 0.25 × sum_t clip(corrected_F_jt − C, 0, sum_i P_i)          kWh
    B   = sum_i min(P_i, E_i / 2 h) + 2 kW × L                          kW
    Q   = max(0, min(M, B − 45 kW − percentile_95(D) / 2 h))           kW

M is the aggregate power and two-hour energy ceiling in the original simulator. The empirical percentile takes sorted zero-based index floor(0.95 n). D includes paths with impossible later peaks. When the first hour's predicted mean net load exceeds 1.03 C, Q is zero. The 45 kW cushion and cutoff were selected on development data. They do not prove feasibility. The rule and reader also had access to this formula. Their own selected settings used the 85th percentile, 45 and 40 kW cushions respectively and an additional lower-tail capacity cap.

At 18:45 the adaptive forecast can change pack and recharge plans. At 19:00 the controller rechecks available packs. Neither event changes Q. Swaps can reclaim held packs. Dispatch uses expiring packs first when appropriate, then balances time remaining across supplies subject to power and energy limits. The common C++ engine checks dispatch bounds. Its 19:00–21:00 credited power is the average of min(Q, discharge) across eight slots. The weakest slot is their minimum. One shortfall above 0.000001 kW counts as a miss. Overload means any residual violation above that tolerance from 18:00 to midnight. Excess energy sums residual kW times 0.25 h.

## Selection and comparisons

The 186 settings in [policies.json](policies.json) use 12 common worlds 200–211. We excluded the first 90 retained dates per city from development. On the remaining 356 pre-May city-days, each family maximized credited kW subject to 4% conditional misses, 95% participation, at most 0.5% requesting drivers refused and no more overload than the 65% adaptive anchor (15.069%). [Selection](selection.csv) records all scores. The first four entries in [frozen.json](frozen.json) are the anchor and three designated choices. Other entries are diagnostics. Earlier project work had seen the later demand. This is a chronological reanalysis.

All means weight each city equally and each retained date equally within city. For a setting a let g, o, m, p be its mean credited power, overload indicator, missed pledge indicator and positive pledge indicator. The conditional miss fraction is m/p. For the retrospective exact test, choose nonnegative weights w summing to one over complete settings in one family.

    maximize    sum_a w_a g_a
    subject to  sum_a w_a o_a = overload of the 65% anchor
                sum_a w_a (m_a − 0.048 p_a) ≤ 0
                sum_a w_a p_a ≥ 0.95

The last inequality makes the denominator positive, so multiplying the conditional miss constraint by it preserves the inequality. The stricter diagnostic repeats the last two constraints per city using one shared weight vector. It matches overload across the two cities combined. Every setting represents a complete history, with no switching based on future outcomes. Even so, the optimized weights use the scored sample. An expected mixture can contain individual settings which fail a limit.

[Referee](referee.py) and [independent solver](independent.py) agree on the pooled optimum. Paired percentile intervals resample calendar weeks across cities with the same multiplicities, recomputing the target and reoptimizing within each draw for the retrospective comparison. All 2,000 draws support the pooled AI–rule comparison, 1,998 support the stricter one. Fixed-policy intervals keep settings fixed. The intervals condition on completed histories and simulated draws. They exclude model uncertainty and repeated searches. See [longer blocks](intervals.txt), [fresh blocks](fresh-intervals.txt) and [100,000 draws](precision.txt).

With the full AI's exact decision settings held constant, the count rule delivered 104.28 kW, the reader 107.96 kW and full AI 116.86 kW. When each is tuned separately the reader delivers more, so neither comparison establishes universal forecast superiority. The next test should lock both candidates on new dates with real pack requests and validate per-city reliability.

## Physical check and sensitivity

For any j of the first four slots and k later slots, the most one store can contribute is min(E, P(j+k)/4) kWh. Each pack can supply at most min(4.6, 2k/4) kWh after 19:00. If the sum of the largest j early and k later quarter-hour deficits in kWh exceeds these limits combined, at least one slot must overload. [The bound](floor.py) grants perfect equipment, full charge, full pump relief and all spare sets with no recharge burden. It forces at least 15.68% overall overload even with zero commitment. The 5% service goal concerns missed promises only.

Without retuning, the AI delivered 76.90 kW with no shared battery, missing 2.07% with 20.01% overload. With three batteries it delivered 197.07 kW with 4.64% misses and 15.79% overload. In the latter case the tuned rule had 15.66% overload. The one-battery advantage does not automatically transfer.

[Impact](impact.py) uses folder 21's four worlds 300–303 and 150 simulated seasons, each with fifty two-hour cuts and a shortage of 25% of usual load. It applies mean nightly relief throughout the window, an approximation that can hide weak quarters. Its inferred INR 2,581 per kW-year assumes the same annual cost of INR 1,053,871 and includes pump and displaced charging relief. Bangladesh in that file uses cached Chronos forecasts with the same pledge parameters. The separate Bangladesh directory studies a different three-battery controller.
