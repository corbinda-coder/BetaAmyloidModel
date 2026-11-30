"""Bayesian calibration of amyloid_model_v2 with PyDREAM (course step 6: parameter estimation).

calibrate_v2.py gives one least-squares point estimate. Here the same 4 calibrated
parameters are sampled with DREAM(ZS) (Shockley et al. 2018, PyDREAM), giving a
posterior *ensemble* of parameter sets that all fit the 5 human targets within their
uncertainty. ensemble_v2.py then turns the ensemble into prediction bands.

Priors (log10 space): uniform, 1.5 decades either side of the least-squares fit
(a 1,000-fold range per parameter) [assumed: broad, uninformative].

Likelihood: independent Gaussians on the 5 targets of calibrate_v2.py. The widths
below are the assumed observation uncertainties [assumed; set from the spread in
the cited cohorts, not reported as SDs]:
  T1 age amyloid+          65 yr    sd 2 yr     (reference individual, assumed)
  T2 yr SUVR 1.2 -> 1.5    12 yr    sd 2 yr     [ref 21, AIBL]
  T3 SUVR at +19.2 yr      2.2      sd 0.1      [ref 21, AIBL]
  T4 deposition at +10 yr  0.052/h  sd 0.01/h   [ref 3, SILK]
  T5 neuron loss at +10 yr 0.60     sd 0.05     [refs 18, 22]

Usage:  python dream_v2.py [iterations per batch] [max batches]
Runs batches of DREAM iterations until the Gelman-Rubin statistic is < 1.2 for all
parameters (or max batches is reached). Chains are saved in dream_v2_out/.
"""
import os
import sys
import numpy as np
from scipy.stats import norm, uniform

import sim_v2 as s
from calibrate_v2 import FIT

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'dream_v2_out')
NAME = os.path.join(OUT, 'amyloid_v2')

# least-squares fit (calibrate_v2.py), used only to centre the priors and start the chains
LS_FIT = {'f_enrich': 4974.0, 'k_grow': 3.771e-05, 'P_scale': 1812.0, 'k_die': 0.000286}
X_LS = np.log10([LS_FIT[k] for k in FIT])
HALF_WIDTH = 1.5          # decades

TARGETS = [  # (name, readout, mean, sd)
    ('T1 age amyloid+', lambda r: r['age_amyloid_pos'], 65.0, 2.0),
    ('T2 yr SUVR 1.2->1.5', lambda r: r['age_amyloid_pos'] - r['age_suvr_1p2'], 12.0, 2.0),
    ('T3 SUVR at +19.2 yr', lambda r: r['suvr_pos_plus19'], 2.2, 0.1),
    ('T4 deposition at +10 yr', lambda r: r['deposition_pos_plus10'], 0.052, 0.01),
    ('T5 neuron loss at +10 yr', lambda r: r['loss_pos_plus10'], 0.60, 0.05),
]
_LIKES = [norm(loc=m, scale=sd) for _, _, m, sd in TARGETS]


def likelihood(logp):
    """log-likelihood of one parameter vector (log10 values, order = FIT)."""
    try:
        r = s.readouts(s.run({k: 10 ** v for k, v in zip(FIT, logp)}))
    except Exception:
        return -np.inf
    total = 0.0
    for (_, f, _, _), like in zip(TARGETS, _LIKES):
        v = f(r)
        if not np.isfinite(v):          # e.g. never amyloid-positive before 90
            return -np.inf
        total += like.logpdf(v)
    return total


def main():
    from pydream.core import run_dream
    from pydream.parameters import SampledParam
    from pydream.convergence import Gelman_Rubin

    niter = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    max_batches = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    nchains = 5
    os.makedirs(OUT, exist_ok=True)

    priors = [SampledParam(uniform, loc=x - HALF_WIDTH, scale=2 * HALF_WIDTH) for x in X_LS]
    rng = np.random.default_rng(1)
    start = [X_LS + rng.normal(0, 0.05, len(FIT)) for _ in range(nchains)]

    chains, logps = None, None
    for batch in range(max_batches):
        sp, lp = run_dream(priors, likelihood, nchains=nchains, niterations=niter, start=start,
                           restart=batch > 0, model_name=NAME, adapt_gamma=True, gamma_levels=4,
                           history_thin=1, multitry=False, verbose=False)
        sp, lp = [np.asarray(c) for c in sp], [np.asarray(l) for l in lp]
        chains = sp if chains is None else [np.vstack([a, b]) for a, b in zip(chains, sp)]
        logps = lp if logps is None else [np.vstack([a, b]) for a, b in zip(logps, lp)]
        start = [c[-1] for c in chains]
        for i, (c, l) in enumerate(zip(chains, logps)):
            np.save(f'{NAME}_chain{i}_params.npy', c)
            np.save(f'{NAME}_chain{i}_logps.npy', l)
        n = chains[0].shape[0]
        gr = Gelman_Rubin(np.array([c[n // 2:] for c in chains]))
        acc = np.mean([np.mean(np.any(np.diff(c, axis=0) != 0, axis=1)) for c in chains])
        best = max(float(l.max()) for l in logps)
        print(f'batch {batch + 1}: {n} iterations/chain, acceptance {acc:.2f}, '
              f'max logL {best:.2f}, Gelman-Rubin {np.round(gr, 3)}', flush=True)
        if np.all(gr < 1.2):
            print('converged (all GR < 1.2)')
            break
    else:
        print('WARNING: not converged within max batches')

    burn = chains[0].shape[0] // 2
    post = np.vstack([c[burn:] for c in chains])
    print(f'\nPosterior (second half of {nchains} chains, {len(post)} samples), log10 and value:')
    for j, k in enumerate(FIT):
        q = np.percentile(post[:, j], [2.5, 50, 97.5])
        print(f'  {k:9s} median {10 ** q[1]:.4g}  95% CI [{10 ** q[0]:.4g}, {10 ** q[2]:.4g}]'
              f'  (LS fit {LS_FIT[k]:.4g})')


if __name__ == '__main__':
    main()
