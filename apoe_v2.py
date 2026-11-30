"""APOE genotype subgroups for the amyloid_model_v2 virtual population.

population_v2.py could reproduce the prevalence of amyloid positivity [ref 23] only
with a ~77% person-to-person CV in Abeta42 production and clearance, which is
implausibly wide. Jansen 2015 [ref 23] also reports that the age at which 15% of
cognitively normal people are amyloid-positive depends strongly on APOE genotype:
    e4/e4 ~40, e2/e4 ~50, e3/e4 ~55, e3/e3 ~65, e2/e3 ~95 years.
Here genotype is added as a discrete, known source of variation.

Mechanism [assumed]: each APOE allele changes Abeta42 clearance multiplicatively,
log-additive per allele (e3 = reference):
    log clearance multiplier = a2 * n_e2 + a4 * n_e4
(APOE4 slows Abeta clearance in mouse models; whether e4 acts mainly through
clearance or through seeding/aggregation in humans is not settled, so this is a
modelling choice.)

Each person i with genotype g:
    J_prod_i      = J_prod      x exp(sigma * z1)
    k_ftr_young_i = k_ftr_young x exp(mu + a2*n2_g + a4*n4_g + sigma * z2)

Fitted [calibrated]: mu, sigma, a2, a4 (4 parameters) to 7 targets [ref 23]:
    overall prevalence 10% at 50 and 44% at 90 (95% CIs as weights), and the
    age at 15% positive for 5 genotypes (stated as 'approximately'; SD 3 yr assumed).
Check (not fitted): e4 carriers have 2-3x the prevalence of noncarriers [ref 23].

Genotype frequencies [assumed]: Hardy-Weinberg with allele frequencies e2 0.08,
e3 0.78, e4 0.14 (typical European values; to verify against a population source).
A sensitivity check refits with e4 frequency 0.10 and 0.20.

Output: apoe_v2.png and printed fit.  Usage: python apoe_v2.py [people, default 2000] [--show]
"""
import os
import sys
import numpy as np
import matplotlib.pyplot as plt
from multiprocessing import Pool
from scipy.interpolate import RegularGridInterpolator
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
AGES = np.arange(30.0, 100.01, 1.0)          # extended to 100 (e2/e3 target is ~95)
GRID = np.linspace(-4.0, 3.0, 36)            # natural-log multipliers
GENOTYPES = [('ε2/ε2', 2, 0), ('ε2/ε3', 1, 0), ('ε2/ε4', 1, 1),
             ('ε3/ε3', 0, 0), ('ε3/ε4', 0, 1), ('ε4/ε4', 0, 2)]
AGE15 = {'ε4/ε4': 40, 'ε2/ε4': 50, 'ε3/ε4': 55, 'ε3/ε3': 65, 'ε2/ε3': 95}   # [ref 23]
AGE15_SD = 3.0                                                                  # [assumed]
OVERALL = [(50, 0.10, 0.08, 0.13), (90, 0.44, 0.37, 0.51)]                      # [ref 23]
NZ = 6000


def genotype_freqs(p2=0.08, p4=0.14):
    p3 = 1 - p2 - p4
    f = {'ε2/ε2': p2 * p2, 'ε2/ε3': 2 * p2 * p3, 'ε2/ε4': 2 * p2 * p4,
         'ε3/ε3': p3 * p3, 'ε3/ε4': 2 * p3 * p4, 'ε4/ε4': p4 * p4}
    return np.array([f[g] for g, *_ in GENOTYPES])


def run_person(args):
    """(log production mult, log clearance mult) -> SUVR, N_alive on AGES, young Abeta."""
    lj, lk = args
    import sim_v2 as s
    from amyloid_model_v2 import model
    P = model.parameters
    pv = {'J_prod': P['J_prod'].value * np.exp(lj), 'k_ftr_young': P['k_ftr_young'].value * np.exp(lk)}
    pre = s.simulator().run(param_values=pv, tspan=np.linspace(0, s.EQUILIBRATION_H, 31))
    df = s.simulator().run(param_values=pv, initials=pre.species[-1],
                           tspan=(AGES - s.AGE0) * s.H_PER_YR).dataframe
    return df['SUVR'].values, df['N_alive'].values, df['Ab_monomer'].values[0]


def first_crossing(ages, y, level):
    idx = np.where(y >= level)[0]
    if len(idx) == 0:
        return np.nan
    i = idx[0]
    if i == 0:
        return ages[0]
    return ages[i - 1] + (level - y[i - 1]) / (y[i] - y[i - 1]) * (ages[i] - ages[i - 1])


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    nums = [a for a in sys.argv[1:] if not a.startswith('--')]
    npeople = int(nums[0]) if nums else 2000

    # ------------------------------------------------- 1. grid: SUVR(age) over (lj, lk)
    jobs = [(lj, lk) for lj in GRID for lk in GRID]
    with Pool(min(8, os.cpu_count() or 1)) as pool:
        grid_out = pool.map(run_person, jobs, chunksize=8)
    S = np.array([o[0] for o in grid_out]).reshape(len(GRID), len(GRID), len(AGES))
    suvr_at = RegularGridInterpolator((GRID, GRID, AGES), S, bounds_error=False, fill_value=None)

    rng = np.random.default_rng(3)
    Z = rng.standard_normal((NZ, 2))

    def prev_curves(x, freqs):
        """Prevalence(age) for each genotype, using common random numbers Z."""
        mu, sigma, a2, a4 = x
        out = []
        for _, n2, n4 in GENOTYPES:
            lj = np.clip(sigma * Z[:, 0], GRID[0], GRID[-1])
            lk = np.clip(mu + a2 * n2 + a4 * n4 + sigma * Z[:, 1], GRID[0], GRID[-1])
            pts = np.column_stack([np.repeat(lj, len(AGES)), np.repeat(lk, len(AGES)),
                                   np.tile(AGES, NZ)])
            pos = suvr_at(pts).reshape(NZ, len(AGES)) >= 1.5
            out.append(np.maximum.accumulate(pos, axis=1).mean(axis=0))
        curves = np.array(out)                       # (genotypes, ages)
        return curves, freqs @ curves

    def resid(x, freqs, exclude=()):
        curves, overall = prev_curves(x, freqs)
        r = [(np.interp(a, AGES, overall) - p) / ((hi - lo) / 3.92) for a, p, lo, hi in OVERALL]
        for (g, *_), c in zip(GENOTYPES, curves):
            if g in AGE15 and g not in exclude:
                a15 = first_crossing(AGES, c, 0.15)
                a15 = 110.0 if not np.isfinite(a15) else a15
                r.append((a15 - AGE15[g]) / AGE15_SD)
        return np.array(r)

    def fit(freqs, exclude=()):
        best = None
        for x0 in ([0.8, 0.4, 0.5, -0.7], [1.2, 0.3, 0.8, -1.0], [0.5, 0.5, 0.3, -0.4]):
            f = least_squares(resid, x0=x0, args=(freqs, exclude), diff_step=0.03,
                              bounds=([-2, 0.02, -1, -3], [3, 1.2, 3, 1]))
            if best is None or f.cost < best.cost:
                best = f
        return best

    freqs = genotype_freqs()
    f = fit(freqs)
    mu, sigma, a2, a4 = f.x
    curves, overall = prev_curves(f.x, freqs)
    cv = np.sqrt(np.exp(sigma ** 2) - 1)
    print(f'Fit (7 targets, 4 parameters): chi2 = {2 * f.cost:.2f} on 3 degrees of freedom')
    print(f'  mu = {mu:.3f} (e3/e3 median clearance x{np.exp(mu):.2f} vs reference individual)')
    print(f'  sigma = {sigma:.3f}  -> within-genotype CV ≈ {cv:.0%}   (without APOE: ≈77%)')
    print(f'  per e2 allele: clearance x{np.exp(a2):.2f};   per e4 allele: clearance x{np.exp(a4):.2f}')
    print('\nTargets:')
    for a, p, lo, hi in OVERALL:
        print(f'  overall amyloid+ at {a}: model {np.interp(a, AGES, overall):.1%}  Jansen {p:.0%} [{lo:.0%}, {hi:.0%}]')
    for (g, *_), c in zip(GENOTYPES, curves):
        a15 = first_crossing(AGES, c, 0.15)
        tgt = f'Jansen ~{AGE15[g]}' if g in AGE15 else '(no target)'
        print(f'  {g}: 15% positive at {a15:5.1f}   {tgt}')
    names = ['overall 50', 'overall 90'] + [g for g, *_ in GENOTYPES if g in AGE15]
    print('  chi2 contributions: ' + ', '.join(f'{n} {v ** 2:.1f}' for n, v in zip(names, f.fun)))
    fx = fit(freqs, exclude=('ε2/ε4',))
    cx, _ = prev_curves(fx.x, freqs)
    print(f'\nRefit without the ε2/ε4 target (6 targets, 2 dof): chi2 = {2 * fx.cost:.2f}, '
          f'sigma {fx.x[1]:.3f} (CV {np.sqrt(np.exp(fx.x[1] ** 2) - 1):.0%}), '
          f'per-e4 x{np.exp(fx.x[3]):.2f}, per-e2 x{np.exp(fx.x[2]):.2f}')
    print('  15% ages: ' + ', '.join(f'{g} {first_crossing(AGES, c, 0.15):.1f}'
                                     for (g, *_), c in zip(GENOTYPES, cx) if g in AGE15))
    fr = dict(zip([g for g, *_ in GENOTYPES], freqs))
    carriers = [i for i, (_, n2, n4) in enumerate(GENOTYPES) if n4 > 0]
    non = [i for i, (_, n2, n4) in enumerate(GENOTYPES) if n4 == 0]

    def ratio_curve(cv_):
        wc = freqs[carriers] / freqs[carriers].sum()
        wn = freqs[non] / freqs[non].sum()
        return (wc @ cv_[carriers]) / np.maximum(wn @ cv_[non], 1e-9)

    rc = ratio_curve(curves)
    print('\nCheck (not fitted): e4 carrier / noncarrier prevalence (Jansen: 2-3x)')
    for a in (50, 60, 70, 80, 90):
        print(f'  age {a}: {np.interp(a, AGES, rc):.1f}x')

    print('\nSensitivity to the assumed e4 allele frequency:')
    for p4 in (0.10, 0.20):
        fs = fit(genotype_freqs(p4=p4))
        print(f'  e4 freq {p4:.2f}: sigma {fs.x[1]:.3f} (CV {np.sqrt(np.exp(fs.x[1] ** 2) - 1):.0%}), '
              f'per-e4 clearance x{np.exp(fs.x[3]):.2f}, per-e2 x{np.exp(fs.x[2]):.2f}, chi2 {2 * fs.cost:.2f}')

    # ------------------------------------------------- 2. direct simulation of the population
    rng2 = np.random.default_rng(5)
    gi = rng2.choice(len(GENOTYPES), size=npeople, p=freqs / freqs.sum())
    Zp = rng2.standard_normal((npeople, 2))
    people = [(sigma * z1, mu + a2 * GENOTYPES[g][1] + a4 * GENOTYPES[g][2] + sigma * z2)
              for g, (z1, z2) in zip(gi, Zp)]
    with Pool(min(8, os.cpu_count() or 1)) as pool:
        out = pool.map(run_person, people, chunksize=8)
    pos = np.array([first_crossing(AGES, o[0], 1.5) for o in out])
    t50 = np.array([first_crossing(AGES, 1 - o[1], 0.5) for o in out])
    ab0 = np.array([o[2] for o in out])
    print(f'\nDirect simulation, {npeople} people:')
    for a in (50, 60, 70, 80, 90):
        print(f'  amyloid+ by {a}: {np.mean(pos <= a):5.1%}')
    print(f'  age-30 soluble Aβ42: median {np.median(ab0):.3f} nM, 95% range '
          f'[{np.percentile(ab0, 2.5):.3f}, {np.percentile(ab0, 97.5):.3f}] '
          f'({np.percentile(ab0, 97.5) / np.percentile(ab0, 2.5):.0f}-fold)')
    for k, (g, *_) in enumerate(GENOTYPES):
        m = gi == k
        if m.sum():
            print(f'  {g}: n = {m.sum():4d}, amyloid+ by 90 {np.mean(pos[m] <= 90):5.1%}, '
                  f'50% neuron loss by 90 {np.mean(t50[m] <= 90):5.1%}')

    # ---------------------------------------------------------------- figure
    INK, MUTED, GRIDC = '#222222', '#6b6b6b', '#e6e6e6'
    # one sequential blue ramp ordered by risk (e2/e2 lightest -> e4/e4 darkest)
    order = ['ε2/ε2', 'ε2/ε3', 'ε3/ε3', 'ε2/ε4', 'ε3/ε4', 'ε4/ε4']
    ramp = dict(zip(order, ['#b7d3f2', '#86b4e8', '#5592dc', '#2a78d6', '#1c5aa8', '#0f3a73']))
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

    ax = axes[0, 0]
    for (g, *_), c in zip(GENOTYPES, curves):
        ax.plot(AGES, 100 * c, color=ramp[g], lw=2.2, label=f'{g} ({fr[g]:.1%})')
        if g in AGE15:
            ax.plot(AGE15[g], 15, 'D', ms=7, mfc='white', mec=ramp[g], mew=2, zorder=5)
    ax.axhline(15, color=MUTED, lw=1, ls='--')
    ax.text(31, 17, '◇ Jansen 2015: age at 15% positive', fontsize=8.5, color=MUTED)
    h, l = ax.get_legend_handles_labels()
    idx = [l.index(next(x for x in l if x.startswith(g))) for g in order[::-1]]
    ax.legend([h[i] for i in idx], [l[i] for i in idx], frameon=False, fontsize=9, loc='upper left',
              title='genotype (frequency)', title_fontsize=9)
    ax.set_ylim(0, 100)
    style(ax, 'A  Amyloid positivity by APOE genotype', 'Age (years)', '% amyloid-positive')

    ax = axes[0, 1]
    ax.plot(AGES, 100 * overall, color='#2a78d6', lw=2.2, label='with APOE subgroups')
    old = os.path.join(HERE, 'dream_v2_out', 'population_v2.npz')
    if os.path.exists(old):
        op = np.load(old)['pos']
        ax.plot(AGES[AGES <= 90], 100 * np.array([np.mean(op <= a) for a in AGES[AGES <= 90]]),
                color=MUTED, lw=1.8, ls=(0, (4, 2)), label='without APOE (CV 77%)')
    for a, p, lo, hi in OVERALL:
        ax.errorbar(a, 100 * p, yerr=[[100 * (p - lo)], [100 * (hi - p)]], fmt='D', ms=7, mfc='white',
                    mec=INK, mew=1.6, ecolor=INK, capsize=4, zorder=5)
    ax.plot([], [], 'D', ms=7, mfc='white', mec=INK, mew=1.6, label='Jansen 2015 (95% CI)')
    ax.legend(frameon=False, fontsize=9, loc='upper left')
    ax.set_ylim(0, 100)
    style(ax, 'B  Whole population', 'Age (years)', '% amyloid-positive')

    ax = axes[1, 0]
    ax.axhspan(2, 3, color='#2a78d6', alpha=0.12, lw=0)
    ax.text(97, 2.5, 'Jansen 2015:\n2–3×', ha='right', va='center', fontsize=8.5, color=INK)
    m = AGES >= 45
    ax.plot(AGES[m], rc[m], color='#2a78d6', lw=2.2)
    ax.set_ylim(0, max(6, np.nanmax(rc[m]) * 1.1))
    style(ax, 'C  ε4 carriers vs noncarriers (not fitted)', 'Age (years)', 'prevalence ratio')

    ax = axes[1, 1]
    labels = ['without APOE', 'with APOE\n(all 7 targets)', 'with APOE\n(ε2/ε4 target dropped)']
    vals = [77, 100 * cv, 100 * np.sqrt(np.exp(fx.x[1] ** 2) - 1)]
    bars = ax.bar(labels, vals, color=[MUTED, '#2a78d6', '#86b4e8'], width=0.5)
    for b_, v in zip(bars, vals):
        ax.text(b_.get_x() + b_.get_width() / 2, v + 2, f'{v:.0f}%', ha='center', fontsize=10, color=INK)
    ax.set_ylim(0, 100)
    style(ax, 'D  Person-to-person spread needed', '', 'CV of production and clearance')
    ax.text(0.98, 0.95, f'per ε4 allele: clearance ×{np.exp(a4):.2f}\nper ε2 allele: clearance ×{np.exp(a2):.2f}',
            transform=ax.transAxes, ha='right', va='top', fontsize=9.5, color=INK)

    fig.suptitle('Amyloid model v2: APOE genotype as a source of person-to-person variation',
                 x=0.01, ha='left', fontsize=13, fontweight='bold', color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    path = os.path.join(HERE, 'apoe_v2.png')
    fig.savefig(path, dpi=150, facecolor='white')
    np.savez(os.path.join(HERE, 'dream_v2_out', 'apoe_v2.npz'), x=f.x, curves=curves, ages=AGES,
             genotype=gi, pos=pos, t50=t50)
    print(f'\nsaved {path}')
    if '--show' in sys.argv:
        plt.show()


if __name__ == '__main__':
    main()
