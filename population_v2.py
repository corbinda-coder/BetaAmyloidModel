"""Extrinsic variability: a virtual population for amyloid_model_v2.

stochastic_v2.py shows intrinsic (reaction-level) noise averages out at brain scale,
so it cannot explain why only some people become amyloid-positive. The alternative
is extrinsic variability: people differ in their rate constants. SILK studies
measure Abeta42 production and clearance in each person [refs 3, 19], so these are
the two rates varied here.

Each virtual person i gets
    J_prod_i      = J_prod      x exp(sigma * z1_i)
    k_ftr_young_i = k_ftr_young x exp(mu + sigma * z2_i)      z1, z2 ~ N(0, 1)
  sigma : person-to-person SD of log production and log clearance  [calibrated]
  mu    : log clearance of the population median relative to the calibrated
          reference individual (who is amyloid-positive at 65)         [calibrated]
Both are fitted to the prevalence of amyloid positivity among cognitively normal
people [ref 23, Jansen 2015]: 10% at age 50 and 44% at age 90.

Method: positivity age is computed on a 2-D grid of (log production, log clearance)
multipliers with the ODE, then interpolated for fast fitting; the fitted population
is then simulated directly (no interpolation) for the figure.

Output: population_v2.png, printed fit and population readouts.
Usage:  python population_v2.py [people, default 1000] [--show]
"""
import os
import sys
import numpy as np
import matplotlib.pyplot as plt
from multiprocessing import Pool
from scipy.interpolate import RegularGridInterpolator
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
GRID = np.linspace(-2.5, 2.5, 31)            # natural-log multipliers (x0.08 to x12)
NEVER = 150.0                                  # stand-in age for 'not positive by 90'
JANSEN = [(50, 0.10, 0.08, 0.13), (90, 0.44, 0.37, 0.51)]   # age, prevalence, 95% CI [ref 23]
STRIDE = 5


def person(args):
    """(log production mult, log clearance mult) -> readouts and coarse trajectories."""
    lj, lk = args
    import sim_v2 as s
    from amyloid_model_v2 import model
    P = model.parameters
    df = s.run({'J_prod': P['J_prod'].value * np.exp(lj),
                'k_ftr_young': P['k_ftr_young'].value * np.exp(lk)})
    pos = s.crossing_age(df['SUVR'], 1.5)
    t50 = s.crossing_age(1 - df['N_alive'], 0.5)
    return (pos, t50, df['SUVR'].values[::STRIDE], df['N_alive'].values[::STRIDE],
            df['Ab_monomer'].values[0])


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    import sim_v2 as s
    nums = [a for a in sys.argv[1:] if not a.startswith('--')]
    npeople = int(nums[0]) if nums else 1000

    # ---------------------------------------------- 1. grid of positivity ages
    jobs = [(lj, lk) for lj in GRID for lk in GRID]
    with Pool(min(8, os.cpu_count() or 1)) as pool:
        grid_out = pool.map(person, jobs, chunksize=8)
    POS = np.array([o[0] for o in grid_out]).reshape(len(GRID), len(GRID))
    POS = np.where(np.isfinite(POS), POS, NEVER)
    # Interpolate SUVR at each target age, which is smooth in the parameters (positivity age
    # jumps to 'never' at the boundary, so interpolating it biases the fit).
    ages_c = s.AGES[::STRIDE]
    SUVR_AT = {a: RegularGridInterpolator(
        (GRID, GRID), np.array([o[2][int(np.argmin(np.abs(ages_c - a)))] for o in grid_out]).reshape(
            len(GRID), len(GRID)), bounds_error=False, fill_value=None) for a, *_ in JANSEN}

    # how much does positivity age depend on production/clearance only through their ratio?
    lj, lk = np.meshgrid(GRID, GRID, indexing='ij')
    fin = POS < NEVER
    ratio = (lj - lk)[fin]
    resid = POS[fin] - np.polyval(np.polyfit(ratio, POS[fin], 3), ratio)
    print(f'Grid: {fin.mean():.0%} of (production, clearance) combinations positive by 90; '
          f'positivity age explained by production/clearance ratio alone with residual SD '
          f'{resid.std():.2f} yr')

    # ---------------------------------------------- 2. fit mu, sigma to Jansen
    rng = np.random.default_rng(3)
    Z = rng.standard_normal((20000, 2))

    def prevalence(mu, sigma, ages):
        pts = np.column_stack([sigma * Z[:, 0], mu + sigma * Z[:, 1]])
        pts = np.clip(pts, GRID[0], GRID[-1])
        return np.array([np.mean(SUVR_AT[a](pts) >= 1.5) for a, *_ in ages])

    def resid_fn(x):
        prev = prevalence(x[0], x[1], JANSEN)
        return [(p - target) / ((hi - lo) / 3.92) for p, (_, target, lo, hi) in zip(prev, JANSEN)]

    fit = least_squares(resid_fn, x0=[0.4, 0.3], bounds=([-1.0, 0.02], [1.2, 0.8]), diff_step=0.02)
    mu, sigma = fit.x
    prev_fit = prevalence(mu, sigma, JANSEN)
    clipped = np.mean(np.abs(np.column_stack([sigma * Z[:, 0], mu + sigma * Z[:, 1]])) > GRID[-1])
    print(f'\nFitted: mu = {mu:.3f} (median clearance x{np.exp(mu):.2f} vs reference individual), '
          f'sigma = {sigma:.3f} (CV ≈ {np.sqrt(np.exp(sigma ** 2) - 1):.0%})')
    for (a, target, lo, hi), p in zip(JANSEN, prev_fit):
        print(f'  amyloid+ at {a}: model {p:.1%}, Jansen {target:.0%} [{lo:.0%}, {hi:.0%}]')
    print(f'  ({clipped:.2%} of draws fall outside the grid and are clamped to its edge)')

    # ---------------------------------------------- 3. simulate the fitted population directly
    rng2 = np.random.default_rng(5)
    Zp = rng2.standard_normal((npeople, 2))
    people = [(sigma * z1, mu + sigma * z2) for z1, z2 in Zp]
    with Pool(min(8, os.cpu_count() or 1)) as pool:
        out = pool.map(person, people, chunksize=8)
    pos = np.array([o[0] for o in out])
    t50 = np.array([o[1] for o in out])
    suvr = np.array([o[2] for o in out])
    alive = np.array([o[3] for o in out])
    ab0 = np.array([o[4] for o in out])
    ages = s.AGES[::STRIDE]
    ever = np.isfinite(pos)

    prev_curve = np.array([np.mean(pos <= a) for a in ages])
    print(f'\nDirect simulation of {npeople} people:')
    for a in (50, 60, 65, 70, 80, 90):
        print(f'  amyloid+ by {a}: {np.mean(pos <= a):5.1%}    50% neuron loss by {a}: {np.mean(t50 <= a):5.1%}')
    a15 = ages[np.argmax(prev_curve >= 0.15)] if np.any(prev_curve >= 0.15) else np.nan
    print(f'  age at which 15% are amyloid+: {a15:.1f}  (Jansen: ~65 for APOE e3/e3, 55 for e3/e4)')
    gap = (t50 - pos)[ever & np.isfinite(t50)]
    print(f'  among people positive by 90: median {np.median(gap):.1f} yr from positivity to 50% neuron '
          f'loss [IQR {np.percentile(gap, 25):.1f}-{np.percentile(gap, 75):.1f}]')
    print(f'  people with 50% neuron loss by 90 who were never amyloid+: '
          f'{np.sum(np.isfinite(t50) & ~ever)}')
    print(f'  age-30 soluble Aβ42: median {np.median(ab0):.3f} nM, 95% range '
          f'[{np.percentile(ab0, 2.5):.3f}, {np.percentile(ab0, 97.5):.3f}]')

    # ---------------------------------------------------------------- figure
    S1, S2, S3 = '#2a78d6', '#eb6834', '#1baf7a'
    INK, MUTED, GRIDC = '#222222', '#6b6b6b', '#e6e6e6'
    plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK,
                         'xtick.color': MUTED, 'ytick.color': MUTED})
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 10))

    def style(ax, title, xlabel, ylabel):
        ax.set_title(title, loc='left', fontsize=11.5, fontweight='bold', color=INK)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.grid(True, color=GRIDC, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ('top', 'right'):
            ax.spines[sp].set_visible(False)

    # A: prevalence vs Jansen
    ax = axes[0, 0]
    ax.plot(ages, 100 * prev_curve, color=S1, lw=2, label='model population')
    ax.plot(ages, 100 * np.array([np.mean(t50 <= a) for a in ages]), color=S2, lw=2,
            label='50% vulnerable-neuron loss')
    for a, p, lo, hi in JANSEN:
        ax.errorbar(a, 100 * p, yerr=[[100 * (p - lo)], [100 * (hi - p)]], fmt='D', ms=7, mfc='white',
                    mec=INK, mew=1.6, ecolor=INK, capsize=4, zorder=5)
    ax.plot([], [], 'D', ms=7, mfc='white', mec=INK, mew=1.6, label='Jansen 2015 (95% CI), fitted')
    ax.legend(frameon=False, fontsize=9, loc='upper left')
    ax.set_ylim(0, 100)
    style(ax, 'A  Share of the population', 'Age (years)', '% of people')

    # B: SUVR trajectories
    ax = axes[0, 1]
    idx = np.random.default_rng(1).choice(npeople, 120, replace=False)
    for i in idx:
        ax.plot(ages, suvr[i], color=S1 if ever[i] else MUTED, lw=0.7, alpha=0.5)
    ax.axhline(1.5, color=INK, lw=1, ls='--')
    ax.plot([], [], color=S1, lw=1.5, label='becomes amyloid+ by 90')
    ax.plot([], [], color=MUTED, lw=1.5, label='stays negative')
    ax.legend(frameon=False, fontsize=9, loc='upper left')
    ax.set_ylim(1.0, 3.2)
    style(ax, 'B  PET trajectories (120 people)', 'Age (years)', 'SUVR')

    # C: who becomes positive: positivity age over the (production, clearance) plane
    ax = axes[1, 0]
    show = np.where(POS < NEVER, POS, np.nan)
    im = ax.contourf(GRID, GRID, show.T, levels=np.arange(30, 91, 5), cmap='Blues_r')
    ax.contour(GRID, GRID, POS.T, levels=[90], colors=INK, linewidths=1.5)
    ax.scatter([p[0] for p in people[:400]], [p[1] for p in people[:400]], s=6, color=S2, alpha=0.6, lw=0)
    ax.plot(0, 0, marker='*', ms=13, color='white', mec=INK)
    ax.annotate('reference individual\n(calibrated, amyloid+ at 65)', (0, 0), xytext=(-2.4, 1.6),
                fontsize=8.5, color=INK, arrowprops=dict(arrowstyle='-', color=INK, lw=0.8))
    ax.text(-2.3, 2.3, 'never positive by 90  (orange dots = 400 virtual people)', fontsize=8.5,
            color=INK, va='top')
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label('age at amyloid positivity')
    ticks = np.log([0.1, 0.3, 1, 3, 10])
    ax.set_xticks(ticks, ['×0.1', '×0.3', '×1', '×3', '×10'])
    ax.set_yticks(ticks, ['×0.1', '×0.3', '×1', '×3', '×10'])
    style(ax, 'C  Who becomes amyloid-positive', 'Aβ42 production (vs reference)',
          'Aβ42 clearance (vs reference)')
    ax.grid(False)

    # D: distribution of positivity age and of 50% loss
    ax = axes[1, 1]
    bins = np.arange(30, 91, 2.5)
    ax.hist(pos[ever], bins=bins, color=S1, histtype='step', lw=2,
            label=f'amyloid+ ({ever.mean():.0%} by 90)')
    ax.hist(t50[np.isfinite(t50)], bins=bins, color=S2, histtype='step', lw=2,
            label=f'50% neuron loss ({np.isfinite(t50).mean():.0%} by 90)')
    ax.legend(frameon=False, fontsize=9, loc='upper left')
    style(ax, f'D  Event ages in {npeople} virtual people', 'Age (years)', 'people')

    fig.suptitle(f'Amyloid model v2: person-to-person variation in Aβ42 production and clearance '
                 f'(CV ≈ {np.sqrt(np.exp(sigma ** 2) - 1):.0%})', x=0.01, ha='left', fontsize=13,
                 fontweight='bold', color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    path = os.path.join(HERE, 'population_v2.png')
    fig.savefig(path, dpi=150, facecolor='white')
    np.savez(os.path.join(HERE, 'dream_v2_out', 'population_v2.npz'), grid=GRID, pos_grid=POS, mu=mu,
             sigma=sigma, people=np.array(people), pos=pos, t50=t50)
    print(f'\nsaved {path}')
    if '--show' in sys.argv:
        plt.show()


if __name__ == '__main__':
    main()
