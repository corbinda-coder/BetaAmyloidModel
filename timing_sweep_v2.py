"""Treatment-timing sweep for amyloid_model_v2 over the PyDREAM posterior ensemble.

ensemble_v2.py showed that the benefit of a treatment started at 65 depends almost
entirely on how close each parameter set is to 50% neuron loss at 65. This script
asks the question directly: how does the delay in 50% neuron loss change with the
age at which treatment starts?

For each posterior parameter set and each start age (40-85), the untreated state at
that age is continued with the treatment applied (the clock restarts with
age0 = start age, as in sensitivity_v2.py). Simulations are extended to age 120 so
large delays are not capped at 90. A treatment started after 50% loss has delay 0.

Output: timing_sweep_v2.png and a printed table.
Usage:  python timing_sweep_v2.py [number of posterior samples, default 200] [--show]
"""
import os
import sys
import numpy as np
import matplotlib.pyplot as plt
from multiprocessing import Pool

from ensemble_v2 import TREATMENTS, load_posterior, NAME   # noqa: F401  (same treatments)

HERE = os.path.dirname(os.path.abspath(__file__))
AGE_END = 120.0
STARTS = np.arange(40.0, 85.01, 2.5)
EXAMPLE_STARTS = (50.0, 60.0, 65.0, 70.0, 80.0)


def ages_ext():
    import sim_v2 as s
    return np.arange(s.AGE0, AGE_END + 1e-9, 0.05)


def crossing(ages, y, level=0.5):
    idx = np.where(y >= level)[0]
    if len(idx) == 0:
        return np.nan
    i = idx[0]
    if i == 0:
        return ages[0]
    return ages[i - 1] + (level - y[i - 1]) / (y[i] - y[i - 1]) * (ages[i] - ages[i - 1])


def baseline(pv):
    """Untreated run, age 30-120: (ages, dataframe, species)."""
    import sim_v2 as s
    A = ages_ext()
    pre = s.simulator().run(param_values=pv, tspan=np.linspace(0, s.EQUILIBRATION_H, 31))
    res = s.simulator().run(param_values=pv, initials=pre.species[-1], tspan=(A - s.AGE0) * s.H_PER_YR)
    return A, res.dataframe, np.asarray(res.species)


def treated_from(pv, A, species, start, mult):
    """Continue the untreated state at `start` with the treatment. Returns (ages, N_alive)."""
    import sim_v2 as s
    from amyloid_model_v2 import model
    i = int(round((start - s.AGE0) / 0.05))
    a2 = A[i:]
    tv = {k: model.parameters[k].value * m for k, m in mult.items()}
    seg = s.simulator().run(initials=species[i], tspan=(a2 - start) * s.H_PER_YR,
                            param_values={**pv, **tv, 'age0': start}).dataframe
    return a2, seg['N_alive'].values


def sweep_sample(logp):
    from calibrate_v2 import FIT
    pv = {k: 10 ** v for k, v in zip(FIT, logp)}
    A, df, sp = baseline(pv)
    t50 = crossing(A, 1 - df['N_alive'].values)
    pos = crossing(A, df['SUVR'].values, 1.5)
    t50c = t50 if np.isfinite(t50) else AGE_END
    delays = np.zeros((len(TREATMENTS), len(STARTS)))
    for j, (_, mult) in enumerate(TREATMENTS):
        for k, a in enumerate(STARTS):
            if t50c <= a:
                continue                                  # already past 50% loss: no benefit
            a2, n = treated_from(pv, A, sp, a, mult)
            t = crossing(a2, 1 - n)
            delays[j, k] = (t if np.isfinite(t) else AGE_END) - t50c
    return delays, t50c, pos


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    nums = [a for a in sys.argv[1:] if not a.startswith('--')]
    nsamp = int(nums[0]) if nums else 200
    post, nchains, niter = load_posterior()
    rng = np.random.default_rng(11)
    draw = post[rng.choice(len(post), size=min(nsamp, len(post)), replace=False)]
    print(f'Posterior pool {len(post)}; sweeping {len(draw)} samples x {len(STARTS)} start ages x '
          f'{len(TREATMENTS)} treatments')
    with Pool(min(8, os.cpu_count() or 1)) as pool:
        out = pool.map(sweep_sample, list(draw), chunksize=2)
    D = np.array([o[0] for o in out])            # (n, treatments, starts)
    T50 = np.array([o[1] for o in out])
    POS = np.array([o[2] for o in out])
    capped = np.mean(D + T50[:, None, None] >= AGE_END - 1e-6, axis=0)

    # ---------------------------------------------------------------- table
    print('\nDelay in age at 50% neuron loss (yr), median [95% CI], by treatment start age:')
    head = f'{"start":>6s}' + ''.join(f'{n.split(chr(10))[0]:>30s}' for n, _ in TREATMENTS)
    print(head)
    for k, a in enumerate(STARTS):
        row = f'{a:6.1f}'
        for j in range(len(TREATMENTS)):
            lo, md, hi = np.percentile(D[:, j, k], [2.5, 50, 97.5])
            flag = '*' if capped[j, k] > 0.05 else ' '
            row += f'{md:12.1f} [{lo:5.1f}, {hi:5.1f}]{flag}'.rjust(30)
        print(row)
    print('* more than 5% of samples still above 50% surviving at age 120 (delay is a lower bound)')

    print('\nSummary per treatment (median curve):')
    for j, (n, _) in enumerate(TREATMENTS):
        med = np.median(D[:, j], axis=0)
        k = int(np.argmax(med))
        half = med[k] / 2
        after = np.where((STARTS > STARTS[k]) & (med < half))[0]
        a_half = STARTS[after[0]] if len(after) else np.nan
        print(f'  {n.replace(chr(10), " "):48s} max {med[k]:5.1f} yr when started at {STARTS[k]:.1f}; '
              f'falls below half of that by {a_half:.1f}')

    rel = STARTS[None, :] - POS[:, None]           # start age relative to own amyloid positivity
    bins = np.arange(-25, 22.6, 2.5)
    centers = (bins[:-1] + bins[1:]) / 2

    print(f'\nUntreated: amyloid+ {np.median(POS):.1f}, 50% loss {np.median(T50):.1f} (medians)')

    # --------------------------------------------------------------- figure
    S1, S2, S3 = '#2a78d6', '#eb6834', '#1baf7a'
    INK, MUTED, GRID = '#222222', '#6b6b6b', '#e6e6e6'
    COLS = (S1, S2, S3)
    plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK,
                         'xtick.color': MUTED, 'ytick.color': MUTED})
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.6))

    def style(ax, title, xlabel, ylabel):
        ax.set_title(title, loc='left', fontsize=11.5, fontweight='bold', color=INK)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.grid(True, color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ('top', 'right'):
            ax.spines[sp].set_visible(False)

    short = ['antibody', 'BACE inhibitor', 'anti-inflammatory']
    ax = axes[0]
    for j, c in enumerate(COLS):
        q = np.percentile(D[:, j], [2.5, 25, 50, 75, 97.5], axis=0)
        ax.fill_between(STARTS, q[1], q[3], color=c, alpha=0.25, lw=0)
        ax.plot(STARTS, q[2], color=c, lw=2, label=TREATMENTS[j][0].split('\n')[0])
        ax.plot(STARTS, q[2], 'o', ms=4, color=c)
    ax.axvspan(np.percentile(POS, 2.5), np.percentile(POS, 97.5), color=MUTED, alpha=0.08, lw=0)
    ax.text(np.median(POS), 15.5, 'amyloid+\n(95% of\nensemble)', ha='center',
            va='top', fontsize=8.5, color=MUTED)
    ax.set_xlim(39, 80)
    ax.legend(frameon=False, fontsize=8.5, loc='lower left', bbox_to_anchor=(0.0, 0.11))
    style(ax, 'A  Benefit vs treatment start age', 'Age treatment starts (years)',
          'Delay in 50% neuron loss (years)\nmedian and 50% band')

    ax = axes[1]
    for j, c in enumerate(COLS):
        x, y = rel.ravel(), D[:, j].ravel()
        med, lo, hi, cx = [], [], [], []
        for b0, b1, cc in zip(bins[:-1], bins[1:], centers):
            m = (x >= b0) & (x < b1)
            if m.sum() >= 20:
                q = np.percentile(y[m], [25, 50, 75])
                lo.append(q[0]); med.append(q[1]); hi.append(q[2]); cx.append(cc)
        ax.fill_between(cx, lo, hi, color=c, alpha=0.25, lw=0)
        ax.plot(cx, med, color=c, lw=2, label=short[j])
    ax.axvline(0, color=INK, lw=1)
    ax.set_xlim(-25, 12)
    ax.legend(frameon=False, fontsize=8.5, loc='upper right')
    ax.text(0.5, 10.5, 'amyloid-positive\n(SUVR 1.5)', fontsize=8.5, color=MUTED,
            va='top')
    style(ax, 'B  Same, relative to each person\'s positivity', 'Treatment start − age amyloid+ (years)',
          'Delay in 50% neuron loss (years)')

    # C: example trajectories, antibody, posterior-median parameter set
    from calibrate_v2 import FIT
    pv = {k: 10 ** v for k, v in zip(FIT, np.median(post, axis=0))}
    A, df, sp = baseline(pv)
    ax = axes[2]
    ax.plot(A, df['N_alive'], color=INK, lw=2, label='untreated')
    shades = plt.cm.Blues(np.linspace(0.95, 0.4, len(EXAMPLE_STARTS)))
    for a, c in zip(EXAMPLE_STARTS, shades):
        a2, n = treated_from(pv, A, sp, a, TREATMENTS[0][1])
        ax.plot(a2, n, color=c, lw=2, label=f'antibody from {a:.0f}')
        ax.plot(a, n[0], 'o', ms=6, color=c)
    ax.axhline(0.5, color=MUTED, lw=1, ls='--')
    ax.set_xlim(30, 110)
    ax.set_ylim(0, 1.05)
    ax.legend(frameon=False, fontsize=8.5, loc='lower left')
    style(ax, 'C  Antibody start age (posterior-median set)', 'Age (years)', 'Surviving vulnerable neurons')

    fig.suptitle(f'Amyloid model v2: when should treatment start? ({len(draw)} posterior parameter sets)',
                 x=0.01, ha='left', fontsize=13, fontweight='bold', color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    path = os.path.join(HERE, 'timing_sweep_v2.png')
    fig.savefig(path, dpi=150, facecolor='white')
    np.savez(os.path.join(HERE, 'dream_v2_out', 'timing_sweep_v2.npz'), delays=D, t50=T50, pos=POS,
             starts=STARTS)
    print(f'\nsaved {path}')
    if '--show' in sys.argv:
        plt.show()


if __name__ == '__main__':
    main()
