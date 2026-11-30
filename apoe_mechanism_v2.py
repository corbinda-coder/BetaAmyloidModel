"""Which mechanism for APOE? Model selection between clearance and aggregation effects.

apoe_v2.py let each APOE allele scale Abeta42 clearance. That fit Jansen 2015 [ref 23]
poorly (chi2 26.7, 3 dof), separated ε4 carriers too sharply in midlife, and needed
a large per-ε4 clearance effect (x0.41). Here three mechanisms are compared on the
same data, each with the same within-genotype spread in production and clearance:

  clearance    each allele scales young clearance  k_ftr_young x exp(a2*n2 + a4*n4)
  aggregation  each allele scales aggregation      f_enrich    x exp(b2*n2 + b4*n4)
               (f_enrich sets primary and secondary nucleation, k ∝ f_enrich^2)
  both         both effects (6 parameters)

Targets (7) as in apoe_v2.py [ref 23]: overall prevalence at 50 and 90, and the age at
15% positive for 5 genotypes. Models are ranked by chi2 and AIC = chi2 + 2k.
Check (not fitted): ε4 carrier / noncarrier prevalence ratio, 2-3x [ref 23].

All three use one ODE grid over (log production, log clearance, log f_enrich)
multipliers and ages 30-100, interpolated in 4-D.
Output: apoe_mechanism_v2.png and printed comparison.
Usage: python apoe_mechanism_v2.py [--show]
"""
import os
import sys
import numpy as np
import matplotlib.pyplot as plt
from multiprocessing import Pool
from scipy.interpolate import RegularGridInterpolator
from scipy.optimize import least_squares

from apoe_v2 import AGES, GENOTYPES, AGE15, AGE15_SD, OVERALL, genotype_freqs, first_crossing

HERE = os.path.dirname(os.path.abspath(__file__))
GJ = np.linspace(-3.0, 3.0, 25)        # log production multiplier
GK = np.linspace(-3.5, 3.0, 27)        # log clearance multiplier
GF = np.linspace(-1.5, 1.5, 13)        # log f_enrich multiplier
NZ = 3000

MECHS = {   # name: (parameter names, starting points)
    'clearance': (['mu', 'sigma', 'a2', 'a4'],
                  [[0.95, 0.53, 0.52, -0.89], [0.8, 0.4, 0.5, -0.5]]),
    'aggregation': (['mu', 'sigma', 'b2', 'b4'],
                    [[0.9, 0.5, -0.3, 0.4], [0.7, 0.4, -0.5, 0.25], [1.1, 0.3, -0.2, 0.6]]),
    'both': (['mu', 'sigma', 'a2', 'a4', 'b2', 'b4'],
             [[0.9, 0.5, 0.3, -0.4, -0.2, 0.2], [0.95, 0.53, 0.52, -0.89, 0, 0], [0.9, 0.5, 0, 0, -0.3, 0.4]]),
}


def run_point(args):
    lj, lk, lf = args
    import sim_v2 as s
    from amyloid_model_v2 import model
    P = model.parameters
    pv = {'J_prod': P['J_prod'].value * np.exp(lj), 'k_ftr_young': P['k_ftr_young'].value * np.exp(lk),
          'f_enrich': P['f_enrich'].value * np.exp(lf)}
    try:
        pre = s.simulator().run(param_values=pv, tspan=np.linspace(0, s.EQUILIBRATION_H, 31))
        df = s.simulator().run(param_values=pv, initials=pre.species[-1],
                               tspan=(AGES - s.AGE0) * s.H_PER_YR).dataframe
        return df['SUVR'].values
    except Exception:
        return np.full(len(AGES), np.nan)


def unpack(name, x):
    p = dict(zip(MECHS[name][0], x))
    return p['mu'], p['sigma'], p.get('a2', 0.0), p.get('a4', 0.0), p.get('b2', 0.0), p.get('b4', 0.0)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    cache = os.path.join(HERE, 'dream_v2_out', 'apoe_mechanism_grid.npz')
    if os.path.exists(cache):
        S = np.load(cache)['S']
        print('loaded cached grid')
    else:
        jobs = [(a, b, c) for a in GJ for b in GK for c in GF]
        print(f'simulating {len(jobs)} grid points...', flush=True)
        with Pool(min(12, os.cpu_count() or 1)) as pool:
            out = pool.map(run_point, jobs, chunksize=16)
        S = np.array(out).reshape(len(GJ), len(GK), len(GF), len(AGES))
        np.savez(cache, S=S, GJ=GJ, GK=GK, GF=GF, AGES=AGES)
    nbad = np.isnan(S).any(axis=-1).sum()
    print(f'grid {S.shape[:3]}, failed points: {nbad}')
    S = np.where(np.isnan(S), 1.1, S)
    interp = RegularGridInterpolator((GJ, GK, GF, AGES), S, bounds_error=False, fill_value=None)

    rng = np.random.default_rng(3)
    Z = rng.standard_normal((NZ, 2))
    freqs = genotype_freqs()
    carriers = [i for i, g in enumerate(GENOTYPES) if g[2] > 0]
    non = [i for i, g in enumerate(GENOTYPES) if g[2] == 0]

    def curves_for(name, x):
        mu, sigma, a2, a4, b2, b4 = unpack(name, x)
        out = []
        for _, n2, n4 in GENOTYPES:
            lj = np.clip(sigma * Z[:, 0], GJ[0], GJ[-1])
            lk = np.clip(mu + a2 * n2 + a4 * n4 + sigma * Z[:, 1], GK[0], GK[-1])
            lf = np.full(NZ, np.clip(b2 * n2 + b4 * n4, GF[0], GF[-1]))
            pts = np.column_stack([np.repeat(lj, len(AGES)), np.repeat(lk, len(AGES)),
                                   np.repeat(lf, len(AGES)), np.tile(AGES, NZ)])
            pos = interp(pts).reshape(NZ, len(AGES)) >= 1.5
            out.append(np.maximum.accumulate(pos, axis=1).mean(axis=0))
        c = np.array(out)
        return c, freqs @ c

    def age15s(c):
        return {g: first_crossing(AGES, ci, 0.15) for (g, *_), ci in zip(GENOTYPES, c)}

    def resid(x, name):
        c, overall = curves_for(name, x)
        r = [(np.interp(a, AGES, overall) - p) / ((hi - lo) / 3.92) for a, p, lo, hi in OVERALL]
        a15 = age15s(c)
        for g in AGE15:
            v = a15[g] if np.isfinite(a15[g]) else 110.0
            r.append((v - AGE15[g]) / AGE15_SD)
        return np.array(r)

    def ratio(c):
        wc = freqs[carriers] / freqs[carriers].sum()
        wn = freqs[non] / freqs[non].sum()
        return (wc @ c[carriers]) / np.maximum(wn @ c[non], 1e-9)

    lo_b = {'mu': -2, 'sigma': 0.02, 'a2': -1, 'a4': -3, 'b2': -1.5, 'b4': -0.5}
    hi_b = {'mu': 3, 'sigma': 1.2, 'a2': 3, 'a4': 1, 'b2': 0.5, 'b4': 1.5}
    results = {}
    for name, (pnames, starts) in MECHS.items():
        best = None
        for x0 in starts:
            f = least_squares(resid, x0=x0, args=(name,), diff_step=0.03,
                              bounds=([lo_b[p] for p in pnames], [hi_b[p] for p in pnames]))
            if best is None or f.cost < best.cost:
                best = f
        c, overall = curves_for(name, best.x)
        chi2 = 2 * best.cost
        k = len(pnames)
        results[name] = dict(x=best.x, chi2=chi2, aic=chi2 + 2 * k, k=k, curves=c, overall=overall,
                             a15=age15s(c), ratio=ratio(c), fun=best.fun)

    names_t = ['overall 50', 'overall 90'] + list(AGE15)
    print('\nModel comparison (7 targets):')
    print(f'{"mechanism":12s} {"k":>2s} {"chi2":>7s} {"dof":>4s} {"AIC":>7s} {"ΔAIC":>6s} {"CV":>5s}   parameters')
    amin = min(r['aic'] for r in results.values())
    for name, r in results.items():
        mu, sigma, a2, a4, b2, b4 = unpack(name, r['x'])
        cv = np.sqrt(np.exp(sigma ** 2) - 1)
        par = f'mu {mu:.2f}'
        if 'a4' in MECHS[name][0]:
            par += f', clearance per ε4 ×{np.exp(a4):.2f}, per ε2 ×{np.exp(a2):.2f}'
        if 'b4' in MECHS[name][0]:
            par += f', f_enrich per ε4 ×{np.exp(b4):.2f}, per ε2 ×{np.exp(b2):.2f}'
        print(f'{name:12s} {r["k"]:2d} {r["chi2"]:7.2f} {7 - r["k"]:4d} {r["aic"]:7.2f} {r["aic"] - amin:6.2f} '
              f'{cv:5.0%}   {par}')
    print('\nAge at 15% positive (Jansen):  ' + '  '.join(f'{g} ~{v}' for g, v in AGE15.items()))
    for name, r in results.items():
        print(f'  {name:12s}' + '  '.join(f'{g} {r["a15"][g]:5.1f}' for g in AGE15))
    print('\nchi2 contributions:')
    for name, r in results.items():
        print(f'  {name:12s}' + ', '.join(f'{n} {v ** 2:.1f}' for n, v in zip(names_t, r['fun'])))
    print('\nCheck (not fitted): ε4 carrier / noncarrier prevalence ratio (Jansen 2-3x)')
    for name, r in results.items():
        print(f'  {name:12s}' + '  '.join(f'{a}: {np.interp(a, AGES, r["ratio"]):.1f}x' for a in (50, 60, 70, 80, 90)))
    print('\nPrediction: young (age 30) soluble Aβ42, ε4/ε4 relative to ε3/ε3 (median person)')
    for name, r in results.items():
        mu, sigma, a2, a4, b2, b4 = unpack(name, r['x'])
        print(f'  {name:12s} ×{np.exp(-2 * a4):.2f}  (clearance-driven; aggregation effects leave it ≈ unchanged)')

    # ---------------------------------------------------------------- figure
    COL = {'clearance': '#2a78d6', 'aggregation': '#eb6834', 'both': '#1baf7a'}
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

    ax = axes[0, 0]
    gl = list(AGE15)
    y = np.arange(len(gl))
    ax.errorbar([AGE15[g] for g in gl], y, xerr=AGE15_SD, fmt='D', ms=8, mfc='white', mec=INK, mew=1.6,
                ecolor=INK, capsize=3, label='Jansen 2015 (± 3 yr assumed)', zorder=5)
    for j, (name, r) in enumerate(results.items()):
        ax.plot([r['a15'][g] for g in gl], y + (j - 1) * 0.18, 'o', ms=7, color=COL[name], label=name)
    ax.set_yticks(y, gl)
    ax.legend(frameon=False, fontsize=9, loc='lower right')
    style(ax, 'A  Age at which 15% are amyloid-positive', 'Age (years)', 'APOE genotype')

    ax = axes[0, 1]
    ax.axhspan(2, 3, color=MUTED, alpha=0.12, lw=0)
    ax.text(99, 2.5, 'Jansen 2015: 2–3×', ha='right', va='center', fontsize=8.5, color=INK)
    m = AGES >= 45
    for name, r in results.items():
        ax.plot(AGES[m], r['ratio'][m], color=COL[name], lw=2.2, label=name)
    ax.legend(frameon=False, fontsize=9, loc='upper right')
    ax.set_ylim(0, 10)
    style(ax, 'B  ε4 carriers vs noncarriers (not fitted)', 'Age (years)', 'prevalence ratio')

    best_name = min(results, key=lambda n: results[n]['aic'])
    ax = axes[1, 0]
    order = ['ε2/ε2', 'ε2/ε3', 'ε3/ε3', 'ε2/ε4', 'ε3/ε4', 'ε4/ε4']
    ramp = dict(zip(order, ['#b7d3f2', '#86b4e8', '#5592dc', '#2a78d6', '#1c5aa8', '#0f3a73']))
    for (g, *_), c in zip(GENOTYPES, results[best_name]['curves']):
        ax.plot(AGES, 100 * c, color=ramp[g], lw=2.2, label=g)
        if g in AGE15:
            ax.plot(AGE15[g], 15, 'D', ms=7, mfc='white', mec=ramp[g], mew=2, zorder=5)
    ax.axhline(15, color=MUTED, lw=1, ls='--')
    h, l = ax.get_legend_handles_labels()
    ax.legend([h[l.index(g)] for g in order[::-1]], order[::-1], frameon=False, fontsize=9, loc='upper left')
    ax.set_ylim(0, 100)
    style(ax, f'C  Best model ({best_name}): positivity by genotype', 'Age (years)', '% amyloid-positive')

    ax = axes[1, 1]
    nm = list(results)
    vals = [results[n]['aic'] - amin for n in nm]
    bars = ax.bar(nm, vals, color=[COL[n] for n in nm], width=0.55)
    for b_, n in zip(bars, nm):
        r = results[n]
        cv = np.sqrt(np.exp(unpack(n, r['x'])[1] ** 2) - 1)
        ax.text(b_.get_x() + b_.get_width() / 2, b_.get_height() + 0.4,
                f'χ² {r["chi2"]:.1f} ({7 - r["k"]} dof)\nspread CV {cv:.0%}', ha='center', fontsize=9, color=INK)
    ax.set_ylim(0, max(vals) * 1.35 + 2)
    style(ax, 'D  Model selection (lower is better)', '', 'ΔAIC vs best model')

    fig.suptitle('Amyloid model v2: does APOE act on Aβ clearance or on aggregation?', x=0.01, ha='left',
                 fontsize=13, fontweight='bold', color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    path = os.path.join(HERE, 'apoe_mechanism_v2.png')
    fig.savefig(path, dpi=150, facecolor='white')
    np.savez(os.path.join(HERE, 'dream_v2_out', 'apoe_mechanism_fits.npz'),
             **{f'{n}_x': r['x'] for n, r in results.items()})
    print(f'\nsaved {path}')
    if '--show' in sys.argv:
        plt.show()


if __name__ == '__main__':
    main()
