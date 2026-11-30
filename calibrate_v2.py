"""Calibrate the four [calibrated] parameters of amyloid_model_v2 to human targets.

Step 5-6 of the course workflow ("compare model behaviors to experimental data;
parameter estimation"). This is a least-squares point estimate; a Bayesian
ensemble (PyDREAM, as in the course) is the natural next step.

Targets (reference numbers as in parameter_sources_v2.py):
  T1  amyloid PET positivity (SUVR 1.5) at age 65      [assumed reference individual]
  T2  12.0 yr from SUVR 1.2 to 1.5                      [ref 21, AIBL]
  T3  SUVR ~2.2 about 19 yr after positivity            [ref 21, AIBL]
  T4  Abeta42 deposition 0.052 /h, 10 yr after positivity  [ref 3]
  T5  ~60% loss of vulnerable neurons 10 yr after positivity
      (60% entorhinal layer II loss by CDR 0.5 [ref 18]; CDR change ~10 yr after
       amyloid rise in DIAN [ref 22])

Usage: python calibrate_v2.py      (prints the fitted values to paste into the model)
"""
import numpy as np
from scipy.optimize import least_squares
import sim_v2 as s

FIT = ['f_enrich', 'k_grow', 'P_scale', 'k_die']
TARGETS = [  # (name, readout function, target value, tolerance used as residual scale)
    ('T1 age amyloid+', lambda r: r['age_amyloid_pos'], 65.0, 1.0),
    ('T2 yr SUVR 1.2->1.5', lambda r: r['age_amyloid_pos'] - r['age_suvr_1p2'], 12.0, 1.0),
    ('T3 SUVR at +19.2 yr', lambda r: r['suvr_pos_plus19'], 2.2, 0.05),
    ('T4 deposition at +10 yr', lambda r: r['deposition_pos_plus10'], 0.052, 0.005),
    ('T5 neuron loss at +10 yr', lambda r: r['loss_pos_plus10'], 0.60, 0.03),
]


def evaluate(logp):
    pv = {k: 10 ** v for k, v in zip(FIT, logp)}
    r = s.readouts(s.run(pv))
    return pv, r


def residuals(logp):
    _, r = evaluate(logp)
    out = []
    for _, f, target, tol in TARGETS:
        v = f(r)
        out.append(20.0 if not np.isfinite(v) else (v - target) / tol)
    return np.array(out)


if __name__ == '__main__':
    from amyloid_model_v2 import model
    x0 = np.log10([model.parameters[k].value for k in FIT])
    x0[0] -= 0.25        # start with later onset than the initial guess
    fit = least_squares(residuals, x0, diff_step=1e-3, x_scale=0.1, max_nfev=200, verbose=1)
    pv, r = evaluate(fit.x)
    print('\nFitted parameters:')
    for k, v in pv.items():
        print(f'  {k:10s} = {v:.4g}')
    print('\nTargets:')
    for name, f, target, tol in TARGETS:
        print(f'  {name:28s} target {target:<8g} model {f(r):.4g}')
    print('\nAll readouts:', {k: round(float(v), 4) for k, v in r.items()})
