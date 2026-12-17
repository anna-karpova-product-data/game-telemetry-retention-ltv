"""Synthetic stress test of completer-only quest metrics. Run: python analyze.py."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
TARGET = 10_000
SHARES = [5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]


def simulate(seed=42, n=2000):
    """Full trajectories are simulation ground truth, unavailable for real quitters."""
    rng = np.random.default_rng(seed)
    rows = []
    for player in range(n):
        skill = rng.lognormal(0, .55)
        total, battle = 0, 0
        while total < TARGET:
            battle += 1
            damage = int(rng.gamma(4, 51 * skill))
            total += damage
            rows.append((player, battle, damage, total))
    return pd.DataFrame(rows, columns=['player_id', 'battle', 'damage', 'cumulative_damage'])


def km(data):
    """Discrete Kaplan–Meier; tied completions precede censoring."""
    out, survival, greenwood = [(0, len(data), 0, 0, 1., 1., 1.)], 1., 0.
    for t in sorted(data.duration.unique()):
        n = int((data.duration >= t).sum())
        d = int(((data.duration == t) & data.event).sum())
        c = int(((data.duration == t) & ~data.event).sum())
        survival *= 1 - d / n
        if d and n > d:
            greenwood += d / (n * (n - d))
        if 0 < survival < 1:
            se = np.sqrt(greenwood) / abs(np.log(survival))
            z = np.log(-np.log(survival))
            lower, upper = np.exp(-np.exp(z + 1.96 * se)), np.exp(-np.exp(z - 1.96 * se))
        else:
            lower = upper = survival
        out.append((t, n, d, c, survival, lower, upper))
    return pd.DataFrame(out, columns=['battle', 'at_risk', 'events', 'censored', 'survival', 'lower', 'upper'])


def main():
    logs = simulate()
    truth = logs.groupby('player_id', sort=False).tail(1)[['player_id', 'battle']].rename(columns={'battle':'true_battles'})
    truth = truth.sort_values(['true_battles', 'player_id']).reset_index(drop=True)
    full_median = float(truth.true_battles.median())
    results = []
    for share in SHARES:
        count = round(len(truth) * share / 100)
        observed = truth.iloc[:count].true_battles
        m = float(observed.median())
        results.append({'completion_share_pct':share, 'completers':count, 'cohort':len(truth),
                        'completer_median_battles':m, 'full_cohort_median_battles':full_median,
                        'underestimate_battles':full_median-m,
                        'relative_underestimate_pct':100*(full_median-m)/full_median})
    scenarios = pd.DataFrame(results)
    scenarios.to_csv(ROOT/'completion_scenarios.csv', index=False)
    # Separate demonstration: independent administrative censoring in battle counts.
    rng = np.random.default_rng(100)
    horizon = rng.integers(30, 121, size=len(truth))
    data = pd.DataFrame({'duration':np.minimum(truth.true_battles.to_numpy(), horizon),
                         'event':truth.true_battles.to_numpy() <= horizon})
    curve = km(data)
    curve.to_csv(ROOT/'km_table.csv', index=False)
    crossings = curve.loc[curve.survival <= .5, 'battle']
    summary = {'cohort':len(truth), 'full_cohort_median_battles':full_median,
               'independently_censored_count':int((~data.event).sum()),
               'km_median_battles':int(crossings.iloc[0]) if len(crossings) else None}
    pd.Series(summary, name='value').to_csv(ROOT/'summary.csv', index_label='metric')
    print(pd.Series(summary).to_string())
    print(scenarios.to_string(index=False))
    plt.rcParams.update({'font.size':11, 'axes.spines.top':False, 'axes.spines.right':False, 'svg.fonttype':'none'})
    fig,(ax,bx)=plt.subplots(1,2,figsize=(14,5.2))
    ax.plot(scenarios.completion_share_pct, scenarios.completer_median_battles, 'o-', color='#5278bf', alpha=.7, lw=2.5, label='Median among completers')
    ax.axhline(full_median, color='#8a6bb5', alpha=.7, ls='--', lw=2, label=f'Full cohort median: {full_median:g}')
    ax.set(xlabel='Share completing quest (%)', ylabel='Battles to target', title='The faster players finish, the easier it looks', xticks=SHARES)
    ax.legend(fontsize=9, loc='lower right')
    bx.bar(scenarios.completion_share_pct.astype(str), scenarios.relative_underestimate_pct, color='#8a6bb5', alpha=.7)
    bx.set(xlabel='Share completing quest (%)', ylabel='Underestimate vs full median (%)', title='Error from completer-only analysis', ylim=(0,100))
    fig.suptitle('Survivorship bias across completion rates', fontsize=16, fontweight='bold')
    fig.text(.10,-.01,'Synthetic data · Completers are selected as the fastest players · Causal effect not estimated',fontsize=9)
    fig.tight_layout()
    fig.savefig(ROOT/'quest_analysis.svg', bbox_inches='tight')


if __name__ == '__main__':
    main()
