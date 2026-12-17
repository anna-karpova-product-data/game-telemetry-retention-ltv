# Survivorship Bias in Quest Difficulty Analysis

**How much can a completer-only metric underestimate quest difficulty?**

A simulated cohort of 2,000 players has a median of **50 battles** to reach a damage target. We model scenarios in which the fastest 5%, 10%, 20%, …, 100% complete the quest, and compare their median with the entire simulated cohort.

> All data are synthetic. The simulation was deliberately configured to produce a full-cohort median of 50 battles. Completion is deliberately assigned to the fastest players to illustrate selection bias; this is a stress test, not evidence that actual completers always are the fastest.

![Quest completion scenarios and relative underestimation](quest_analysis.svg)

## Results

| Share completing | Completers | Median among completers | Full-cohort median | Underestimate | Relative underestimate |
|---:|---:|---:|---:|---:|---:|
| 5% | 100 | 16 | 50 | 34 | 68% |
| 10% | 200 | 19 | 50 | 31 | 62% |
| 20% | 400 | 25 | 50 | 25 | 50% |
| 30% | 600 | 28 | 50 | 22 | 44% |
| 40% | 800 | 32 | 50 | 18 | 36% |
| 50% | 1,000 | 35 | 50 | 15 | 30% |
| 60% | 1,200 | 37 | 50 | 13 | 26% |
| 70% | 1,400 | 41 | 50 | 9 | 18% |
| 80% | 1,600 | 44 | 50 | 6 | 12% |
| 90% | 1,800 | 47 | 50 | 3 | 6% |
| 100% | 2,000 | 50 | 50 | 0 | 0% |

Here `relative underestimate = (full-cohort median − completers' median) / full-cohort median`. A 68% underestimate means 34 fewer battles relative to the 50-battle reference. Results are computed from simulated battle logs, using each player's first crossing of 10,000 damage; ties at the cutoff are broken deterministically by player ID. These are nested scenarios for the same cohort, not observed completion rates.

**Product risk:** a team might classify a quest as easy based on players who complete it, while setting a target or deadline that many entrants cannot meet. A low completion rate does not itself prove the quest is too difficult or caused churn; investigate quest starts, available time, progress, eligibility and retention.

## Where the missing players are

The [aircraft survivorship bias illustration](https://commons.wikimedia.org/wiki/File:Survivorship-bias.svg) reminds us that returning planes do not represent all planes. Similarly, a completer-only dashboard leaves unfinished quests out of the completion-time distribution. The [drowning child meme](https://knowyourmeme.com/memes/mother-ignoring-kid-drowning-in-a-pool) captures the same blind spot.

## Log reconstruction and its limits

The simulation creates battle logs until every player reaches the threshold; therefore the full-cohort median is known by design. This is a simulation ground truth, not something available for a real player who stopped playing before reaching the threshold. In real data, reconstruct cumulative progress from eligible battles with the right quest window, mode and rules. If a player never crosses the threshold, retain their incomplete observation; do not invent their future completion time. A reconstruction from battles not played under the quest may not predict behavior under quest exposure.

## Kaplan–Meier as a separate censoring example

The script also applies independent administrative censoring to the synthetic threshold-crossing times. Of 2,000 players, 613 are censored; the resulting Kaplan–Meier median is **50 battles**, matching the simulation's known full-cohort median in this particular run. This censoring experiment is separate from the fastest-completer scenarios; it does not treat the 5–100% completer groups as independent censoring.

The event is a reconstructed threshold crossing. Time is the number of battles. At each battle `i`, the estimator multiplies survival by `1 − dᵢ / nᵢ`, where `dᵢ` is the number crossing and `nᵢ` the number still event-free and observed immediately before the battle. Censored players contribute until their final observed battle; ties count events first. The curve estimates the fraction not yet reaching the target; the median is the first battle where it falls to 0.5 or below. `km_table.csv` includes risk counts and pointwise log-log Greenwood intervals.

Kaplan–Meier requires non-informative censoring within the analysis group. Players may stop trying because the quest is difficult, so this assumption may fail and estimates may be biased. Deadline expiry and churn require careful handling, potentially as competing events. If the curve never reaches 0.5, the median cannot be estimated. Report observed completion by deadline and perform sensitivity analyses rather than presenting modeled completion as certainty.

## Run

```bash
python -m pip install -r requirements.txt
python analyze.py
```

The seeded script creates `completion_scenarios.csv`, `summary.csv`, `km_table.csv` and `quest_analysis.svg`. See [ARTICLE.md](ARTICLE.md) for the accompanying article.

## References

- [UCLA: Introduction to survival analysis](https://stats.oarc.ucla.edu/wp-content/uploads/2025/02/survival_r_full.html)
- [Wald's aircraft survivability work and historical context](https://ora.ox.ac.uk/objects/uuid%3A794b7bc2-d281-4dc0-a9ed-b4f95fe9c7b1/files/d2v23vt85n)
