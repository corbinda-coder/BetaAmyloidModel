"""Sensitivity analysis, knockouts and treatments for amyloid_model_v2.

Follows the course necroptosis case study (Harris lectures): perturb each rate
constant by a 70% knockdown (KD, x0.3) and a 10-fold overexpression (OE, x10) and
report the change in a time-to-event readout. Here the readout is the age at which
50% of vulnerable neurons are lost (the analogue of 'time to death', TTD).

Outputs: sensitivity_v2.png and printed tables.
"""
import numpy as np
import matplotlib.pyplot as plt
import sim_v2 as s
from amyloid_model_v2 import model
from parameter_sources_v2 import PARAMETERS

READOUT = 'age_50pct_neuron_loss'
base = s.readouts(s.run())
B = base[READOUT]
print(f'Baseline: amyloid+ at {base["age_amyloid_pos"]:.1f}, 50% neuron loss at {B:.1f}\n')

# --------------------------------------------------- 1. KD / OE sensitivity
SKIP = {'age0', 'age_ref', 'h_per_yr', 'Mg_0', 'N_0', 'K_C', 'SUVR0', 'P_scale'}   # units / readout only
basis = {p[1]: p[4] for p in PARAMETERS}
names = [p.name for p in model.parameters if p.name not in SKIP]


def readout_or_cap(pv):
    try:
        r = s.readouts(s.run(pv))
    except Exception:
        return np.nan, np.nan
    v = r[READOUT]
    return (90.0 if not np.isfinite(v) else v), r['age_amyloid_pos']   # nan = never reached by 90


rows = []
for n in names:
    v0 = model.parameters[n].value
    kd, kd_pos = readout_or_cap({n: v0 * 0.3})
    oe, oe_pos = readout_or_cap({n: v0 * 10})
    rows.append((n, kd - B, oe - B, basis.get(n, ''), kd_pos, oe_pos))
rows.sort(key=lambda r: -max(abs(r[1]), abs(r[2])))

print('Change in age at 50% neuron loss (years); "+" = later (protective). Capped at age 90.')
print(f'{"parameter":14s} {"KD 70%":>8s} {"OE 10x":>8s}  basis')
for n, kd, oe, b, *_ in rows:
    print(f'{n:14s} {kd:8.1f} {oe:8.1f}  {b}')

# ------------------------------------------ 2. knockouts and treatments
P = {p.name: p.value for p in model.parameters}
LIFELONG = [
    ('TREM2 knockout', {'K_O': 1e12}),                              # R14 off
    ('NLRP3 knockout', {'K_P': 1e12, 'f_act_clr': 1.0}),            # R13 off, full phagocytosis
    ('No microglial senescence', {'k_sen': 1e-12}),                 # R18 off
    ('AD clearance defect (−30%)', {'k_ftr_young': P['k_ftr_young'] * 0.7}),
    ('Neprilysin −50%', {'f_enz': P['f_enz'] * 0.5}),
]
FROM_65 = [  # treatment started at age 65 (amyloid positivity)
    ('Control: restart at 65, no change', {}),
    ('Anti-amyloid antibody (plaque clearance ×10)', {'k_clr_p': P['k_clr_p'] * 10}),
    ('BACE inhibitor (production −30%)', {'J_prod': P['J_prod'] * 0.7}),
    ('Anti-inflammatory (cytokine secretion −70%)', {'k_cyt_a': P['k_cyt_a'] * 0.3}),
    ('Senolytic (senescence ×0.3)', {'k_sen': P['k_sen'] * 0.3}),
]


def run_from(start_age, pv):
    """Baseline until start_age, then continue from that state with modified parameters.
    The clock restarts at start_age (age0 = start_age), so age-dependent clearance continues."""
    df = s.run()
    i = int(np.searchsorted(s.AGES, start_age))
    pre = s.simulator().run(tspan=np.linspace(0, s.EQUILIBRATION_H, 31))
    state = s.simulator().run(initials=pre.species[-1], tspan=s.TSPAN[:i + 1]).species[-1]
    ages2 = s.AGES[i:]
    seg = s.simulator().run(initials=state, tspan=(ages2 - start_age) * s.H_PER_YR,
                            param_values={**pv, 'age0': start_age}).dataframe
    df.loc[ages2] = seg[df.columns].values
    return df


scen = [(name, 'lifelong', s.readouts(s.run(pv))) for name, pv in LIFELONG]
scen += [(name, 'from 65', s.readouts(run_from(65.0, pv))) for name, pv in FROM_65]
ctrl = [r for n, _, r in scen if n.startswith('Control')][0]
assert abs(ctrl[READOUT] - B) < 0.05, ('restart control does not reproduce baseline', ctrl[READOUT], B)

print('\nKnockouts and treatments')
print(f'{"scenario":46s} {"when":9s} {"amyloid+":>9s} {"50% loss":>9s} {"Δ yr":>6s} {"loss@90":>8s}')
for name, when, r in scen:
    v = r[READOUT] if np.isfinite(r[READOUT]) else 90.0
    print(f'{name:46s} {when:9s} {r["age_amyloid_pos"]:9.1f} '
          f'{(f"{v:.1f}" if np.isfinite(r[READOUT]) else ">90"):>9s} {v - B:6.1f} {r["neuron_loss_at_90"]:8.2f}')

# ---------------------------------------------------------------- figure
KD_C, OE_C = '#2a78d6', '#eb6834'
INK, MUTED, GRID = '#222222', '#6b6b6b', '#e6e6e6'
top = rows[:16][::-1]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 7.2), gridspec_kw=dict(width_ratios=[1.05, 1]))
y = np.arange(len(top))
a1.barh(y + 0.2, [r[1] for r in top], height=0.38, color=KD_C, label='knockdown 70% (×0.3)')
a1.barh(y - 0.2, [r[2] for r in top], height=0.38, color=OE_C, label='overexpression (×10)')
a1.set_yticks(y, [f'{r[0]}  ({r[3]})' for r in top], fontsize=9)
a1.axvline(0, color=INK, lw=1)
a1.set_xlabel('Change in age at 50% neuron loss (years)   ← earlier | later →')
a1.set_title('A  Parameter sensitivity (16 most influential)', loc='left', fontweight='bold')
a1.legend(frameon=False, loc='lower left', fontsize=9)
cap = 90.0 - B
a1.axvline(cap, color=MUTED, lw=1, ls=(0, (3, 3)))
a1.text(cap - 0.4, len(top) - 0.35, 'not reached\nby age 90 →', ha='right', va='center', fontsize=8,
        color=MUTED)

names2 = [f'{n}\n({w})' for n, w, _ in scen][::-1]
vals2 = [((r[READOUT] if np.isfinite(r[READOUT]) else 90.0) - B) for _, _, r in scen][::-1]
y2 = np.arange(len(scen))
a2.barh(y2, vals2, height=0.6, color=KD_C)
for yi, v, (_, _, r) in zip(y2, vals2, scen[::-1]):
    lab = f'{v:+.1f} yr' + ('  (not reached by 90)' if not np.isfinite(r[READOUT]) else '')
    a2.text(v + (0.3 if v >= 0 else -0.3), yi, lab, va='center', ha='left' if v >= 0 else 'right',
            fontsize=8.5, color=INK)
a2.set_yticks(y2, names2, fontsize=9)
a2.axvline(0, color=INK, lw=1)
a2.set_xlabel('Change in age at 50% neuron loss (years)')
a2.set_title('B  Knockouts and treatments', loc='left', fontweight='bold')
lo, hi = min(vals2 + [0]), max(vals2 + [0])
a2.set_xlim(lo - 4, hi + 9)

for ax in (a1, a2):
    ax.grid(True, axis='x', color=GRID)
    ax.set_axisbelow(True)
    for sp in ('top', 'right'):
        ax.spines[sp].set_visible(False)
fig.suptitle(f'Amyloid model v2: what changes the age at 50% vulnerable-neuron loss (baseline {B:.1f} yr)',
             x=0.01, ha='left', fontsize=13, fontweight='bold')
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig('sensitivity_v2.png', dpi=150, facecolor='white')
print('\nsaved sensitivity_v2.png')
