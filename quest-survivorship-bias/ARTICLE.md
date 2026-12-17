# Survivorship Bias in Quest Design: Are Our Quests Harder Than We Think?

A quest appears easy on the dashboard: successful players need a median of 16 battles. But what if they represent just the fastest 5% of the eligible cohort?

In a deliberately constructed synthetic example, the median for the entire cohort is 50 battles. Looking only at the fastest 5% underestimates that benchmark by 34 battles, or 68%. The figures illustrate an analytical risk, not a result from a real game.

## The players missing from the dashboard

When we calculate battles to completion, the resulting distribution includes people who finished. It can accurately answer: **how long did completers take?** It does not automatically describe the players who started and failed to finish, or who never started.

The connection with survivorship bias is familiar from Abraham Wald's aircraft analysis: damage on returning aircraft only tells us about planes that returned. The [aircraft diagram](https://commons.wikimedia.org/wiki/File:Survivorship-bias.svg) and the [drowning child meme](https://knowyourmeme.com/memes/mother-ignoring-kid-drowning-in-a-pool) both make the missing group visible.

## What happens as completion changes?

We simulate 2,000 players, generate battle damage until each reaches 10,000, and reconstruct their first threshold-crossing battle. The full-cohort median is deliberately set to 50 battles. We then create nested scenarios where the fastest 5%, 10%, 20% and so on are designated as completers.

| Completion share | Median among completers | Full cohort | Underestimate in battles | Relative underestimate |
|---:|---:|---:|---:|---:|
| 5% | 16 | 50 | 34 | 68% |
| 10% | 19 | 50 | 31 | 62% |
| 20% | 25 | 50 | 25 | 50% |
| 30% | 28 | 50 | 22 | 44% |
| 40% | 32 | 50 | 18 | 36% |
| 50% | 35 | 50 | 15 | 30% |
| 60% | 37 | 50 | 13 | 26% |
| 70% | 41 | 50 | 9 | 18% |
| 80% | 44 | 50 | 6 | 12% |
| 90% | 47 | 50 | 3 | 6% |
| 100% | 50 | 50 | 0 | 0% |

Relative underestimate is `(50 − completer median) / 50`. This pattern follows our specific assumption that the fastest players always finish first. Real completion depends on motivation, eligibility, time available, awareness and other factors, so its direction and size must be measured rather than assumed. Completion share here is relative to the whole eligible cohort; in production, report both entrants and eligible players as denominators.

![Results of the synthetic selection scenarios](quest_analysis.svg)

## The product risk

A team could read the completer median, conclude that a quest is easy, and set a target or deadline that a large share of entrants cannot meet. Players may abandon the quest or miss its rewards, leaving an event accessible primarily to a narrower group than intended.

This is a hypothesis, not proof that difficulty caused game churn. Track quest eligibility, entry, progress, completion by deadline, reasons for stopping and subsequent retention. Distinguish leaving a quest from leaving the game. Use player research and experiments before attributing the outcome to quest design.

## Can logs reveal the full picture?

Battle logs let us reconstruct progress for a broader eligible population: order eligible battles, accumulate quest-specific progress and record the first crossing. But if a player never reaches the target while observed, the true number of battles needed remains unknown. The full trajectories in this example are available only because we simulated them. In real data, a battle played without an active quest might not reflect how a player would behave under the quest.

## Kaplan–Meier and unfinished observations

Kaplan–Meier estimates a time-to-event distribution while retaining players whose observations end before completion. Here the event is reaching the reconstructed target and the time scale is battle count. Such unfinished observations are right-censored; they contribute information until the last observed battle. If the estimated unfinished fraction never falls to 50%, the median is not estimable.

In a **separate** synthetic experiment, we impose independent administrative censoring: 613 of 2,000 observations are censored and the Kaplan–Meier median is 50 battles. This experiment must not be confused with the fastest-completer scenarios above. Kaplan–Meier depends on non-informative censoring, an assumption potentially violated if frustration or quest difficulty drives people to stop. Quest expiry and game churn may need alternative or competing-event analysis.

## Better decisions

Keep the completer median, but place it beside completion share, the number of eligible players and entrants, incomplete progress, fixed-deadline completion, segments and a risk table. Then test possible improvements: a lower threshold, a longer deadline, intermediate rewards or alternative routes.

**The question is not just how fast successful players finished. It is whether the quest works for the audience it was designed to reach.**
