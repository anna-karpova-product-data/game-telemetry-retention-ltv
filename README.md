# Game telemetry: retention and observed LTV

A reproducible **synthetic-data prototype** for a product analyst and game team: how do new-player cohorts return, play and monetize? The outputs help identify cohorts and journey steps for investigation; differences are descriptive, not causal. No employer data or production results are used.

## Run

Requires Python 3.11+. No third-party packages are needed.

```bash
python generate.py --database demo.sqlite --seed 42
python report.py --database demo.sqlite --as-of 2026-05-31
python -m unittest discover -s tests -v
```

The generator creates 300 players registered during January–April 2026, synthetic sessions, matches and purchases/refunds. The generator refuses to overwrite an existing database. Dates and IDs are fictional. The SQL is SQLite-specific. `report.py` emits CSV to stdout; redirect it to save the output. SQL files are standalone queries with an `:as_of` parameter (inclusive UTC calendar date).

## Definitions

Each player belongs to the UTC calendar day of registration (D0). An activity is a `session_start`; repeated events count once per player/day. D1, D7 and D30 are exact UTC calendar days after D0. Rolling D7 is activity **at least once during D7–D30 inclusive**, a bounded window, not unbounded lifetime rolling retention. Report a cohort's metric only after its entire observation window has elapsed. `as_of` is inclusive, and activity and payments after it are excluded. No extrapolation occurs.

Financial windows D0–D30 inclusive use all registered players as the denominator for ARPU and observed LTV. ARPPU divides net revenue by the number of players with at least one positive purchase, even if subsequently refunded; payer conversion uses that same payer definition divided by cohort size. Net revenue is purchases less refunds; zero-value transactions do not make a payer. Fully refunded players remain payers and net revenue can be negative. Amounts are USD cents, no conversion. This is observed cohort revenue per player, not forecast LTV.

## Model and quality

`players`: one row per player, `player_id` primary key and UTC registration timestamp. `events`: one row per unique event (`event_id`); `player_id` refers to players; session, match start and match end records have UTC timestamps; matches carry opponent type and match ID. `transactions`: unique transaction ID and a purchase/refund/zero transaction with signed integer USD cents. Duplicate IDs and orphan players fail constraints. UTC timestamps use ISO 8601 `YYYY-MM-DDTHH:MM:SSZ` format. The validation query flags events before registration, orphaned refund references, refund amounts exceeding original purchases, missing match ends, and matches lacking opponent type. Production ingestion needs idempotency, schema enforcement, late-event handling, independent source reconciliation and monitored quality checks.

This simulation assumes independent player behavior and deliberately differs by cohort. It is useful for verifying formulas, not for estimating actual player behavior or business impact. Follow up observed differences with segmentation and randomized experiments before changing matchmaking or offers.

## Example findings (synthetic data, seed 42)

![Synthetic monthly retention](figures/retention.svg)

The chart aggregates the generated players into registration months; the CSV report uses daily cohorts. All four months have reached D30 by May 31, 2026. The small samples (69–81 players per month) mean these are illustrative only.

- D1 retention ranges from 46% to 52% across the four synthetic cohorts; D30 is 5–11%. The later drop identifies a point for further investigation, not a proven cause.
- February D7 retention is 41% versus 24% in April. With small synthetic cohorts and no randomized change, this is not evidence of an actual product effect.
- D30 retention is lower than bounded rolling D7–D30 retention by definition: the latter counts any activity in a much wider window. Their difference is a useful reminder to choose the metric that matches the product question.

Next, examine return journeys and test a specific onboarding hypothesis using randomized assignment and guardrails. Synthetic outcomes are not company results. The figure is a static example generated from the fictional dataset; the generator and SQL are the source of the numbers.
