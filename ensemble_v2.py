"""Ensemble predictions from the PyDREAM posterior of amyloid_model_v2.

Reads the chains written by dream_v2.py, discards the first half of each chain as
burn-in, draws N parameter sets from the rest, and for each set simulates:
  * the untreated trajectory (PET SUVR, oligomers, surviving neurons)
  * three treatments started at age 65 (as in sensitivity_v2.py)
Output: ensemble_v2.png and printed medians with 95% credible intervals.

Usage:  python ensemble_v2.py [number of posterior samples, default 300]
"""
import os
import sys
import numpy as np
import matplotlib.pyplot as plt
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = os.path.join(HERE, 'dream_v2_out', 'amyloid_v2')
READOUT = 'age_50pct_neuron_loss'
START_AGE = 65.0
TREATMENTS = [  # name, parameter -> multiplier (same as sensitivity_v2.py)
    ('Anti-amyloid antibody\n(plaque clearance ×10)', {'k_clr_p': 10.0}),
    ('BACE inhibitor\n(production −30%)', {'J_prod': 0.7}),
    ('Anti-inflammatory\n(cytokine secretion −70%)', {'k_cyt_a': 0.3}),
]


def load_posterior():
    chains, i = [], 0
    while os.path.exists(f'{NAME}_chain{i}_params.npy'):
        chains.append(np.load(f'{NAME}_chain{i}_params.npy'))
        i += 1
    if not chains:
        sys.exit('No chains found: run dream_v2.py first.')
    burn = chains[0].shape[0] // 2
    return np.vstack([c[burn:] for c in chains]), len(chains), chains[0].shape[0]


def simulate_sample(logp):
    """Baseline trajectory + treatment effects for one posterior parameter set."""
    import sim_v2 as s
    from calibrate_v2 import FIT
    from amyloid_model_v2 import model
    pv = {k: 10 ** v for k, v in zip(FIT, logp)}
    df = s.run(pv)
    base = s.readouts(df)
    b = base[READOUT] if np.isfinite(base[READOUT]) else 90.0

    # state at START_AGE under this parameter set, then continue with the treatment
    i = int(np.searchsorted(s.AGES, START_AGE))
    pre = s.simulator().run(param_values=pv, tspan=np.linspace(0, s.EQUILIBRATION_H, 31))
    state = s.simulator().run(param_values=pv, initials=pre.species[-1],
                              tspan=s.TSPAN[:i + 1]).species[-1]
    ages2 = s.AGES[i:]
    deltas = []
    for _, mult in TREATMENTS:
        tv = {k: model.parameters[k].value * m for k, m in mult.items()}
        seg = s.simulator().run(initials=state, tspan=(ages2 - START_AGE) * s.H_PER_YR,
                                param_values={**pv, **tv, 'age0': START_AGE}).dataframe
        d2 = df.copy()
        d2.loc[ages2] = seg[df.columns].values
        t = s.readouts(d2)[READOUT]
        deltas.append((t if np.isfinite(t) else 90.0) - b)
    traj = np.vstack([df['SUVR'].values, df['Ab_oligomer'].values, df['N_alive'].values])
    return traj, base, np.array(deltas)


def ci(x):
    return np.percentile(x, [2.5, 50, 97.5])


def main():
    import sim_v2 as s
    from calibrate_v2 import FIT
    sys.stdout.reconfigure(encoding='utf-8')     # Windows console cannot print × or −
    nums = [a for a in sys.argv[1:] if not a.startswith('--')]
    nsamp = int(nums[0]) if nums else 300
    post, nchains, niter = load_posterior()
    rng = np.random.default_rng(7)
    draw = post[rng.choice(len(post), size=min(nsamp, len(post)), replace=False)]
    print(f'{nchains} chains x {niter} iterations; posterior pool {len(post)}; simulating {len(draw)} samples')

    with Pool(min(8, os.cpu_count() or 1)) as pool:
        results = pool.map(simulate_sample, list(draw), chunksize=4)
    traj = np.array([r[0] for r in results])                 # (n, 3, ages)
    reads = [r[1] for r in results]
    deltas = np.array([r[2] for r in results])               # (n, treatments)
    ages = s.AGES

    def col(key):
        return np.array([r[key] for r in reads], dtype=float)

    print('\nPosterior parameters (median, 95% CI):')
    for j, k in enumerate(FIT):
        lo, md, hi = 10 ** ci(post[:, j])
        print(f'  {k:9s} {md:.4g}  [{lo:.4g}, {hi:.4g}]   ({hi / lo:.1f}-fold range)')
    corr = np.corrcoef(post.T)
    print('\nPosterior correlation (log10):')
    print('           ' + ' '.join(f'{k:>9s}' for k in FIT))
    for k, row in zip(FIT, corr):
        print(f'  {k:9s}' + ' '.join(f'{v:9.2f}' for v in row))

    print('\nPredicted readouts (median, 95% CI):')
    for key, lab in (('age_amyloid_pos', 'age amyloid+ (SUVR 1.5)'),
                     (READOUT, 'age at 50% neuron loss'),
                     ('suvr_at_90', 'SUVR at 90'),
                     ('neuron_loss_at_90', 'neuron loss at 90')):
        v = col(key)
        lo, md, hi = ci(v[np.isfinite(v)])
        print(f'  {lab:26s} {md:7.2f}  [{lo:.2f}, {hi:.2f}]   ({np.mean(~np.isfinite(v)):.0%} not reached)')
    print(f'\nTreatment started at {START_AGE:.0f}: delay of 50% neuron loss (yr; median, 95% CI):')
    for (name, _), d in zip(TREATMENTS, deltas.T):
        lo, md, hi = ci(d)
        print(f'  {name.replace(chr(10), " "):50s} {md:+5.1f}  [{lo:+.1f}, {hi:+.1f}]')
    t50 = col(READOUT)
    late = t50 - START_AGE
    print(f'\nWhy the spread: correlation of each delay with (untreated age at 50% loss − {START_AGE:.0f}):')
    for (name, _), d in zip(TREATMENTS, deltas.T):
        print(f'  {name.replace(chr(10), " "):50s} r = {np.corrcoef(late, d)[0, 1]:+.2f}')
    print(f'  samples already at 50% loss by {START_AGE + 1:.0f}: {np.mean(t50 < START_AGE + 1):.0%}')

    # ------------------------------------------------------------------ figure
    S1, S2, S3 = '#2a78d6', '#eb6834', '#1baf7a'
    INK, MUTED, GRID = '#222222', '#6b6b6b', '#e6e6e6'
    plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK,
                         'xtick.color': MUTED, 'ytick.color': MUTED})
    fig, axes = plt.subplots(2, 3, figsize=(15, 8.6))

    def style(ax, title, xlabel, ylabel):
        ax.set_title(title, loc='left', fontsize=11.5, fontweight='bold', color=INK)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.grid(True, color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ('top', 'right'):
            ax.spines[sp].set_visible(False)

    def band(ax, y, color):
        q = np.percentile(y, [2.5, 25, 50, 75, 97.5], axis=0)
        ax.fill_between(ages, q[0], q[4], color=color, alpha=0.15, lw=0, label='95% band')
        ax.fill_between(ages, q[1], q[3], color=color, alpha=0.35, lw=0, label='50% band')
        ax.plot(ages, q[2], color=color, lw=2, label='median')

    def target(ax, x, y, label, dx=-1.0, dy=0.0, ha='right'):
        ax.plot(x, y, marker='D', ms=7, mfc='white', mec=INK, mew=1.6, zorder=5, ls='none')
        ax.annotate(label, (x, y), xytext=(x + dx, y + dy), fontsize=8.5, color=MUTED, ha=ha, va='center')

    ax = axes[0, 0]
    band(ax, traj[:, 0], S1)
    ax.axhline(1.5, color=MUTED, lw=1, ls='--')
    target(ax, 65, 1.5, 'T1: positive at 65', dy=0.15)
    target(ax, 65 + 19.2, 2.2, 'T3: ≈2.2 at +19.2 yr', dx=-1.5)
    ax.legend(frameon=False, fontsize=9, loc='upper left')
    style(ax, 'A  Amyloid PET signal', 'Age (years)', 'SUVR')

    ax = axes[0, 1]
    band(ax, traj[:, 1], S2)
    style(ax, 'B  Aβ42 oligomer (toxic species)', 'Age (years)', 'nM')

    ax = axes[0, 2]
    band(ax, traj[:, 2], S1)
    target(ax, 75, 0.40, 'T5: ≈60% loss at +10 yr', dy=-0.12)
    ax.set_ylim(0, 1.05)
    style(ax, 'C  Surviving vulnerable neurons', 'Age (years)', 'fraction of initial')

    # D: marginal posteriors, as fold-change from the least-squares fit
    from dream_v2 import X_LS, HALF_WIDTH
    ax = axes[1, 0]
    rel = post - X_LS
    parts = ax.violinplot([rel[:, j] for j in range(len(FIT))], positions=range(len(FIT)),
                          showmedians=True, widths=0.7)
    for b in parts['bodies']:
        b.set_facecolor(S1)
        b.set_alpha(0.45)
    for key in ('cmedians', 'cmins', 'cmaxes', 'cbars'):
        parts[key].set_color(S1)
    ax.axhline(0, color=INK, lw=1)
    ax.set_ylim(-HALF_WIDTH, HALF_WIDTH)
    ax.set_xticks(range(len(FIT)), FIT)
    ax.set_yticks([-1.5, -1, -0.5, 0, 0.5, 1, 1.5], ['÷32', '÷10', '÷3', 'LS fit', '×3', '×10', '×32'])
    style(ax, 'D  Posterior of calibrated parameters', '', 'relative to least-squares fit')
    ax.text(len(FIT) - 0.5, -1.42, 'axis limits = prior range', ha='right', fontsize=8, color=MUTED)

    # E: strongest pairwise correlation
    iu = np.triu_indices(len(FIT), 1)
    a, b = max(zip(*iu), key=lambda ij: abs(corr[ij]))
    ax = axes[1, 1]
    sub = post[rng.choice(len(post), size=min(3000, len(post)), replace=False)]
    ax.scatter(10 ** sub[:, a], 10 ** sub[:, b], s=8, color=S1, alpha=0.3, lw=0)
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.text(0.03, 0.95, f'r = {corr[a, b]:.2f} (log10)', transform=ax.transAxes, fontsize=9, color=INK,
            va='top')
    style(ax, 'E  Strongest parameter trade-off', FIT[a], FIT[b])

    # F: treatment effect distributions
    ax = axes[1, 2]
    y = np.arange(len(TREATMENTS))[::-1]
    for yi, d, c in zip(y, deltas.T, (S1, S2, S3)):
        lo, md, hi = ci(d)
        jit = rng.uniform(-0.18, 0.18, len(d))
        ax.scatter(d, yi + jit, s=8, color=c, alpha=0.35, lw=0)
        ax.plot([lo, hi], [yi, yi], color=INK, lw=2)
        ax.plot(md, yi, 'o', ms=8, mfc='white', mec=INK, mew=1.8)
        ax.annotate(f'{md:+.1f} yr  [{lo:+.1f}, {hi:+.1f}]', (hi, yi), xytext=(6, 9),
                    textcoords='offset points', fontsize=8.5, color=INK)
    ax.set_yticks(y, [n for n, _ in TREATMENTS], fontsize=9)
    ax.axvline(0, color=INK, lw=1)
    ax.set_xlim(left=min(-0.5, deltas.min() - 0.5), right=deltas.max() * 1.45 + 0.5)
    style(ax, f'F  Treatment at {START_AGE:.0f}: delay of 50% loss', 'years (median, 95% CI)', '')

    fig.suptitle(f'Amyloid model v2: PyDREAM posterior ensemble ({len(draw)} parameter sets; '
                 f'◇ = calibration target)', x=0.01, ha='left', fontsize=13, fontweight='bold', color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    out = os.path.join(HERE, 'ensemble_v2.png')
    fig.savefig(out, dpi=150, facecolor='white')
    print(f'\nsaved {out}')
    if '--show' in sys.argv:
        plt.show()


if __name__ == '__main__':
    main()
