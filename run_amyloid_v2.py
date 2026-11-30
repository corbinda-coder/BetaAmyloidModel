"""Simulate amyloid_model_v2 from age 30 to 90, plot against the calibration targets,
and print a summary table.  Output: amyloid_results_v2.png
"""
import os
import numpy as np
import matplotlib.pyplot as plt
import sim_v2 as s

# reference categorical palette (fixed order: blue, orange, aqua)
S1, S2, S3 = '#2a78d6', '#eb6834', '#1baf7a'
INK, MUTED, GRID = '#222222', '#6b6b6b', '#e6e6e6'
TARGET = '#222222'

df = s.run()
r = s.readouts(df)
ages = df.index.values
pos = r['age_amyloid_pos']

plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK,
                     'xtick.color': MUTED, 'ytick.color': MUTED})
fig, axes = plt.subplots(2, 3, figsize=(15, 8.6), sharex=True)


def style(ax, title, ylabel):
    ax.set_title(title, loc='left', fontsize=11.5, fontweight='bold', color=INK)
    ax.set_ylabel(ylabel)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for sp in ('top', 'right'):
        ax.spines[sp].set_visible(False)
    ax.axvline(pos, color=MUTED, lw=1, ls=(0, (2, 3)))


def target(ax, x, y, label, ha='left', dx=1.2, dy=0.0):
    ax.plot(x, y, marker='D', ms=7, mfc='white', mec=TARGET, mew=1.6, zorder=5, ls='none')
    ax.annotate(label, (x, y), xytext=(x + dx, y + dy), fontsize=8.5, color=MUTED, ha=ha, va='center')


def endlabel(ax, y, text, color):
    ax.annotate(text, (ages[-1], y[-1]), xytext=(4, 0), textcoords='offset points',
                fontsize=9, color=INK, va='center')
    ax.plot(ages[-1], y[-1], 'o', ms=5, color=color)


# A. PET
ax = axes[0, 0]
ax.plot(ages, df['SUVR'], color=S1, lw=2)
ax.axhline(1.5, color=MUTED, lw=1, ls='--')
ax.text(31, 1.53, 'amyloid-positive threshold (SUVR 1.5)', fontsize=8.5, color=MUTED)
target(ax, r['age_suvr_1p2'], 1.2, 'T2: 12 yr from 1.2 to 1.5 (AIBL)', dx=-1.0, dy=0.12, ha='right')
target(ax, pos, 1.5, 'T1: positive at 65', dx=-1.0, dy=0.14, ha='right')
target(ax, pos + 19.2, 2.2, 'T3: ≈2.2 at +19.2 yr (AIBL)', dx=-1.5, dy=0.0, ha='right')
style(ax, 'A  Amyloid PET signal', 'SUVR')

# B. soluble Abeta
ax = axes[0, 1]
ax.plot(ages, df['Ab_monomer'], color=S1, lw=2)
ax.plot(ages, df['Ab_oligomer'], color=S2, lw=2)
endlabel(ax, df['Ab_monomer'].values, 'monomer', S1)
endlabel(ax, df['Ab_oligomer'].values, 'oligomer', S2)
ax.legend(['Aβ42 monomer', 'Aβ42 oligomer'], frameon=False, fontsize=9, loc=(0.02, 0.42))
style(ax, 'B  Soluble Aβ42', 'nM')

# C. deposition
ax = axes[0, 2]
ax.plot(ages, df['deposition_rate'], color=S1, lw=2)
target(ax, pos + 10, 0.052, 'T4: 0.052 /h when\namyloid-positive (SILK)', dx=-1.5, dy=0.012, ha='right')
style(ax, 'C  Aβ42 deposition onto plaque', 'per monomer (h⁻¹)')

# D. microglia
ax = axes[1, 0]
for col, c, lab in (('Mg_rest', S1, 'resting'), ('Mg_act', S2, 'activated'), ('Mg_sen', S3, 'senescent')):
    ax.plot(ages, df[col], color=c, lw=2, label=lab)
    endlabel(ax, df[col].values, lab, c)
ax.legend(frameon=False, fontsize=9, loc='center left')
style(ax, 'D  Microglial states', 'fraction of microglia')

# E. cytokines
ax = axes[1, 1]
ax.plot(ages, df['Cytokine'], color=S1, lw=2)
style(ax, 'E  Pro-inflammatory cytokines', 'relative units (1 = half-max)')

# F. neurons
ax = axes[1, 2]
ax.plot(ages, df['N_alive'], color=S1, lw=2)
target(ax, pos + 10, 0.40, 'T5: ≈60% loss 10 yr after\npositivity (vulnerable neurons)', dx=-1.5, dy=-0.17,
       ha='right')
style(ax, 'F  Surviving vulnerable neurons', 'fraction of initial')
ax.set_ylim(0, 1.05)

for ax in axes[1]:
    ax.set_xlabel('Age (years)')
axes[0, 0].text(pos + 0.6, 1.12, f'amyloid+ at {pos:.0f}', fontsize=8.5, color=MUTED)
fig.suptitle('Amyloid model v2: reference individual, age 30–90 (◇ = calibration target)',
             x=0.01, ha='left', fontsize=13, fontweight='bold', color=INK)
fig.tight_layout(rect=(0, 0, 1, 0.96))
fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'amyloid_results_v2.png'),
            dpi=150, facecolor='white')

print('Readouts:')
for k, v in r.items():
    print(f'  {k:24s} {v:8.3f}')
print('\nTrajectory:')
cols = ['SUVR', 'Ab_monomer', 'Ab_oligomer', 'Mg_act', 'Mg_sen', 'Cytokine', 'N_alive']
print(df.loc[[30, 40, 50, 60, 65, 70, 75, 80, 90], cols].round(3).to_string())
peak = df['Ab_monomer'].max()
print(f'\nCheck (not fitted): soluble Aβ42 falls {100 * (1 - df["Ab_monomer"].iloc[-1] / peak):.0f}% '
      f'from its peak by age 90 (CSF Aβ42 is ~30% lower in AD).')

plt.show()   # opens the figure (PyCharm: Plots tool window or a separate window)
