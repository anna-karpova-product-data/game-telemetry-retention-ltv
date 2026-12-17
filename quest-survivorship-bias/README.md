# Survivorship Bias in Quest Difficulty Analysis

**What happens when a quest dashboard only includes players who completed the quest?**

An apparently easy quest can hide a very different experience for players who did not finish it. This case reconstructs progress from battle logs and uses Kaplan–Meier survival analysis to include players whose outcomes are not yet observed.

> All players, events, numbers and results in this repository are synthetic. This is a reproducible demonstration, not a production result or a claim about a real game.

![Comparison of completion distributions and Kaplan–Meier curve](quest_analysis.svg)

## The question behind the dashboard

A quest asks players to deal **10,000 damage**. The standard dashboard reports the number of battles between quest availability and completion, using only players who completed it. That is a useful measure of **completion speed among completers**, but it cannot describe everyone exposed to the quest. The product risk is real: the team may label a quest easy, set its target or deadline accordingly, and leave a large share of entrants unable to finish. Whether that happens must be measured and tested, not inferred from the curve alone.

This is the problem in the familiar [drowning child meme](https://knowyourmeme.com/memes/mother-ignoring-kid-drowning-in-a-pool): the dashboard pays attention to the players who made it, while players who did not are left out of view.

There is a parallel with Abraham Wald's work on aircraft returning from missions. The observed bullet holes came from aircraft that returned; missing aircraft mattered too. The well-known [aircraft illustration](https://commons.wikimedia.org/wiki/File:Survivorship-bias.svg) is an explanatory reconstruction rather than a historical diagram from Wald's report.

## The experiment

We simulate 2,000 eligible players and a sequence of battle damage events. Every player has a 20–60 battle observation horizon. Players with higher simulated damage are more likely to participate in the quest. A participant is marked as an actual completer when their cumulative logged damage reaches the target. Participation and the damage distribution are illustrative assumptions, not empirical claims. The synthetic damage parameters were deliberately adjusted to produce a 30-battle Kaplan–Meier median; they are not calibrated to real players.

We compare three different questions:

| Approach | Population and question | Limitation |
|---|---|---|
| Completers only | Among actual completers, how many battles did completion take? | Excludes non-completers and is subject to selection bias. |
| Log reconstruction | Across the eligible cohort, at which observed battle would cumulative damage first reach 10,000? | Median among observed crossings still excludes players who never cross during follow-up. |
| Kaplan–Meier | What is the estimated distribution of battle count to a reconstructed crossing, accounting for right-censored follow-up? | Relies on non-informative censoring; it does not predict individual future outcomes. |

The reconstruction and Kaplan–Meier share an outcome: the first observed threshold crossing in battle logs. They are **not** estimates of actual quest completion for players who did not participate. Actual quest completion and a hypothetical crossing are distinct outcomes, so differences cannot be attributed solely to survivorship bias.

## Results from the seeded simulation

| Measure | Result |
|---|---:|
| Eligible players | 2,000 |
| Actual completers | 778 |
| Median battles among actual completers | 22 |
| Players with an observed reconstructed crossing | 1,313 |
| Median battles among observed crossings | 24 |
| Players without an observed crossing | 687 |
| Kaplan–Meier estimated median to reconstructed crossing | 30 |

The 22-battle median answers a narrower question than the 30-battle estimate. The comparison is illustrative: different endpoints and assumptions contribute to the gap. The synthetic example was deliberately designed to demonstrate selection and must not be generalized as a real-world effect size.

## How the reconstruction works

1. Define the eligible cohort at quest availability, including players with no completed quest.
2. Apply the actual quest rules to relevant battle events: mode, dates, character, eligibility and target.
3. Order battles for each player and accumulate quest-eligible damage.
4. Record the first battle at or above the threshold. If none is observed, record the last observed battle as right-censored, not as a completion.
5. Compare the completer-only distribution, observed log crossings and the censoring-aware curve. Report denominators, cohort dates and numbers at risk.

This simulation treats every logged battle as quest-eligible. A production implementation needs deduplication, precise quest windows, versioned rules, reliable timestamps and eligibility checks. Players exposed to the quest who play zero battles must remain in the cohort and be handled explicitly; the simulation deliberately includes at least five observed battles per player.

## Kaplan–Meier in battle counts

The event is the first reconstructed crossing of the target. The time scale is battle count since quest availability. For every battle with an event:

`S(t) = product over battles i ≤ t of (1 − dᵢ / nᵢ)`

Here `nᵢ` is the number still under observation and event-free immediately before battle `i`, and `dᵢ` is the number who reach the target at that battle. Censored players remain in the risk set through their last observed battle and leave afterward. Tied events are counted before censoring.

`S(t)` estimates the probability of not yet reaching the target by battle `t`; `1 − S(t)` gives estimated completion. The median is the first battle for which `S(t) ≤ 0.5`. If the curve never reaches 0.5, the median is **not estimable**. The shaded band is a 95% pointwise Greenwood log-log confidence interval; the CSV also includes events, censored counts and players at risk.

### What Kaplan–Meier cannot fix

Standard Kaplan–Meier assumes censoring is independent of the future event time within the analyzed group. This may fail when frustrated players stop playing because the quest is hard. Quest expiry and churn also need careful interpretation, potentially as competing events rather than ordinary censoring. The tail becomes unreliable when few players remain at risk. Report risk tables, censoring reasons, segment-specific curves, sensitivity analyses and a fixed-horizon observed completion rate alongside the estimate.

Players may change modes or behavior when a quest is active. Therefore the reconstruction describes what the **observed sequence** implies; it is not an experimentally identified counterfactual. Randomized quest exposure or carefully designed observational analysis would be needed to evaluate the behavioral effect.

## Product application

Use this analysis to identify quests where the completer dashboard misses a large group of eligible players, and compare patterns for players with different experience or skill. A low completer-only median can create false confidence, leading the team to choose a quest target that excludes a large fraction of entrants. Measure the entry funnel, eligible players, starts, completion by deadline, unfinished progress, retention and reasons for exit; distinguish quest abandonment from game churn. Investigate friction through progression logs and player research, then test changes to thresholds, quest clarity or alternative paths. These are hypotheses for validation, not established causal conclusions.

## Run locally

```bash
python -m pip install numpy pandas matplotlib
python analyze.py
```

The script uses a fixed random seed and writes `summary.csv`, `km_table.csv` and `quest_analysis.svg`. `analyze.py` contains the synthetic data generator, reconstruction and estimator; it requires no private data.

## References

- [UCLA: Introduction to survival analysis](https://stats.oarc.ucla.edu/wp-content/uploads/2025/02/survival_r_full.html)
- [Wald's aircraft survivability work and historical context](https://ora.ox.ac.uk/objects/uuid%3A794b7bc2-d281-4dc0-a9ed-b4f95fe9c7b1/files/d2v23vt85n)
- [Aircraft illustration on Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Survivorship-bias.svg)
