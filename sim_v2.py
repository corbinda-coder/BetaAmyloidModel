"""Shared helpers for simulating amyloid_model_v2 (environment, simulator, readouts)."""
import os

# Make Perl and BioNetGen visible regardless of how the IDE sets up PATH
PERL_BIN = r'C:\Users\corbi\strawberry-perl\perl\bin'
BNG_DIR = r'C:\Users\corbi\BioNetGen-2.9.3'
os.environ['PATH'] = PERL_BIN + os.pathsep + os.environ.get('PATH', '')
os.environ['BNGPATH'] = BNG_DIR

import numpy as np
from pysb.simulator import ScipyOdeSimulator
from amyloid_model_v2 import model

H_PER_YR = 8766.0
AGE0 = 30.0
AGES = np.linspace(30, 90, 1201)                  # 0.05-year grid
TSPAN = (AGES - AGE0) * H_PER_YR

_sim = None


def simulator():
    """One compiled simulator, reused for every run (network generated once)."""
    global _sim
    if _sim is None:
        _sim = ScipyOdeSimulator(model, tspan=TSPAN, compiler='python',
                                 integrator='lsoda', integrator_options=dict(rtol=1e-6, atol=1e-12,
                                                                             mxstep=500000))
    return _sim


EQUILIBRATION_H = 720.0     # 30 days


def run(param_values=None, initials=None, equilibrate=True):
    """Simulate ages 30-90. param_values: dict name -> value overriding the model defaults.

    equilibrate: first settle the fast variables (cytokines, microglial activation, soluble
    Abeta; hours-scale) for 30 days, then start the age-30 run from that state, so the
    plots show no start-up transient. Plaque and neurons barely change in 30 days.
    """
    if equilibrate and initials is None:
        pre = simulator().run(param_values=param_values,
                              tspan=np.linspace(0, EQUILIBRATION_H, 31))
        initials = pre.species[-1]
    res = simulator().run(param_values=param_values, initials=initials)
    df = res.dataframe.copy()
    df.index = AGES
    df.index.name = 'age'
    return df


def crossing_age(series, level):
    """First age at which a rising series reaches level (linear interpolation); nan if never."""
    v = series.values
    idx = np.where(v >= level)[0]
    if len(idx) == 0:
        return np.nan
    i = idx[0]
    if i == 0:
        return AGES[0]
    return AGES[i - 1] + (level - v[i - 1]) / (v[i] - v[i - 1]) * (AGES[i] - AGES[i - 1])


def readouts(df):
    """Scalar readouts used for calibration and sensitivity analysis."""
    suvr = df['SUVR']
    out = dict(
        age_suvr_1p2=crossing_age(suvr, 1.2),
        age_amyloid_pos=crossing_age(suvr, 1.5),       # amyloid positivity (SUVR 1.5)
        suvr_at_90=suvr.iloc[-1],
        age_50pct_neuron_loss=crossing_age(1 - df['N_alive'], 0.5),   # 'time to death' analogue
        neuron_loss_at_90=1 - df['N_alive'].iloc[-1],
    )
    pos = out['age_amyloid_pos']
    for dt, key in ((10, 'loss_pos_plus10'), (19.2, 'suvr_pos_plus19')):
        a = pos + dt
        col = (1 - df['N_alive']) if key.startswith('loss') else suvr
        out[key] = np.interp(a, AGES, col.values) if np.isfinite(a) and a <= 90 else np.nan
    a10 = pos + 10
    out['deposition_pos_plus10'] = (np.interp(a10, AGES, df['deposition_rate'].values)
                                    if np.isfinite(a10) and a10 <= 90 else np.nan)
    return out
