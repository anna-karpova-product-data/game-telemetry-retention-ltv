"""Reproducible synthetic quest analysis. Run: python analyze.py"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
TARGET = 10_000


def simulate(seed=42, n=2000):
    rng = np.random.default_rng(seed)
    rows = []
    for player in range(n):
        skill = rng.lognormal(0, 0.55)
        group = 'Higher damage' if skill >= 1 else 'Lower damage'
        # Observation ends at a fixed battle horizon. Actual participation is
        # less likely among lower-performing players (an illustrative selection).
        participating = rng.random() < 1 / (1 + np.exp(-2.0 * np.log(skill)))
        horizon = int(rng.integers(20, 61))
        total = 0
        for battle in range(1, horizon + 1):
            damage = int(rng.gamma(4, 86 * skill))
            total += damage
            rows.append((player, group, participating, battle, damage, total))
    return pd.DataFrame(rows, columns=['player_id', 'segment', 'participating', 'battle', 'damage', 'cumulative_damage'])


def reconstruct(logs):
    """First observed threshold crossing; otherwise last battle is censored."""
    reached = logs[logs.cumulative_damage >= TARGET].groupby('player_id').head(1)
    last = logs.groupby('player_id').tail(1)
    result = last.set_index('player_id')[['segment', 'participating', 'battle']].rename(columns={'battle': 'duration'})
    event_times = reached.set_index('player_id').battle
    result['event'] = result.index.isin(event_times.index)
    result.loc[event_times.index, 'duration'] = event_times
    return result.reset_index()


def km(data):
    """Discrete Kaplan–Meier, events before censoring at tied battle counts."""
    out, survival, greenwood = [(0, len(data), 0, 0, 1.0, 1.0, 1.0)], 1.0, 0.0
    for t in sorted(data.duration.unique()):
        n = int((data.duration >= t).sum())
        d = int(((data.duration == t) & data.event).sum())
        c = int(((data.duration == t) & ~data.event).sum())
        survival *= 1 - d / n
        if d and n > d:
            greenwood += d / (n * (n - d))
        # Log-log Greenwood intervals; endpoint cases are exact for display.
        if 0 < survival < 1:
            se = np.sqrt(greenwood) / abs(np.log(survival))
            z = np.log(-np.log(survival))
            lower = np.exp(-np.exp(z + 1.96 * se))
            upper = np.exp(-np.exp(z - 1.96 * se))
        else:
            lower = upper = survival
        out.append((t, n, d, c, survival, lower, upper))
    return pd.DataFrame(out, columns=['battle', 'at_risk', 'events', 'censored', 'survival', 'lower', 'upper'])


def median(table):
    crossing = table.loc[table.survival <= 0.5, 'battle']
    return int(crossing.iloc[0]) if len(crossing) else None


def main():
    logs = simulate()
    players = reconstruct(logs)
    completed = players[players.participating & players.event]
    curve = km(players)
    naive_median = float(completed.duration.median())
    reconstructed = players[players.event]
    km_median = median(curve)
    summary = {'cohort': len(players), 'actual_completers': len(completed),
               'naive_median_battles': naive_median,
               'reconstructed_crossers': len(reconstructed),
               'reconstructed_crossers_median_battles': float(reconstructed.duration.median()),
               'unobserved_crossing': int((~players.event).sum()),
               'km_median_battles': km_median}
    print(pd.Series(summary).to_string())
    pd.Series(summary, name='value').to_csv(ROOT / 'summary.csv', index_label='metric')
    curve.to_csv(ROOT / 'km_table.csv', index=False)
    plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False, 'svg.fonttype': 'none'})
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(14, 5.4))
    bins = np.arange(.5, 61.5, 1)
    ax.hist(completed.duration, bins=bins, density=True, alpha=.7, color='#5278bf', label='Actual completers')
    ax.hist(reconstructed.duration, bins=bins, density=True, histtype='step', linewidth=2.5, color='#8a6bb5', label='All observed threshold crossings')
    ax.set(title='Who reaches the target?', xlabel='Battles to observed threshold', ylabel='Density')
    ax.legend(fontsize=9)
    ax.text(.02, .97, f'{(~players.event).sum():,} players never crossed\nwithin the observation window', transform=ax.transAxes, va='top', fontsize=9)
    bx.step(curve.battle, 1 - curve.survival, where='post', color='#5278bf', lw=2.5, label='Kaplan–Meier estimate')
    bx.fill_between(curve.battle.to_numpy(), 1-curve.upper.to_numpy(), 1-curve.lower.to_numpy(), step='post', color='#8a6bb5', alpha=.2, label='95% pointwise CI')
    bx.axhline(.5, color='gray', ls='--', lw=1)
    bx.set(title='Estimated completion across the cohort', xlabel='Battles', ylabel='Estimated completion probability', ylim=(0, 1), xlim=(0, 60))
    bx.legend(fontsize=9, loc='lower right')
    fig.suptitle('The players missing from the quest dashboard', fontsize=16, fontweight='bold')
    fig.text(.1, -.01, 'Synthetic data · Histogram excludes censored observations · KM assumes non-informative censoring', fontsize=9)
    fig.tight_layout()
    fig.savefig(ROOT / 'quest_analysis.svg', bbox_inches='tight')


if __name__ == '__main__':
    main()
