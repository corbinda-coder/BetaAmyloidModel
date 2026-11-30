"""Intrinsic noise in amyloid_model_v2: stochastic simulation (SSA) at increasing system size.

Course Case Study 1 (necroptosis) uses Gillespie's SSA to show that cell-to-cell
variability in time-to-death can come from intrinsic noise alone. This script asks
the same question for amyloid: can the randomness of individual reaction events
explain why some people become amyloid-positive and others do not?

The ODE model is in concentration units (nM, fractions). To run SSA, every species
is converted to copy numbers with one system-size factor
    Omega = copies per model unit (for Abeta: molecules per nM in the volume;
            Omega = 0.602 x V[um^3])
and the rate constants are rescaled so the mean behaviour is unchanged:
zero-order x Omega, bimolecular / Omega, trimolecular / Omega^2, and every
half-saturation constant x Omega. As Omega grows, SSA converges to the ODE.

Readouts per run: age at amyloid positivity (SUVR 1.5) and age at 50% neuron loss.
Output: stochastic_v2.png and a printed table of spread vs Omega.
Usage:  python stochastic_v2.py [runs per Omega, default 40] [--show]
"""
import os
import sys
import numpy as np
import matplotlib.pyplot as plt
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
OMEGAS = [1, 3, 10, 30, 100, 300]   # Omega < 1 rounds the initial neuron count to zero
STRIDE = 5                       # 0.25-yr output grid


def scaled_params(omega):
    from amyloid_model_v2 import model
    P = {p.name: p.value for p in model.parameters}
    d = {k: P[k] * omega for k in ('J_prod', 'Ab_young', 'Mg_0', 'N_0',            # zero-order, initials
                                   'K_P', 'K_O', 'K_C', 'K_D', 'K_str', 'P_scale')}  # saturation, readout
    d.update({k: P[k] / omega for k in ('f_mg', 'kn_vitro', 'k_grow', 'k_clr_p', 'k_dcl')})  # bimolecular
    d['k2_vitro'] = P['k2_vitro'] / omega ** 2                                      # trimolecular
    return d


def crossing(ages, y, level):
    idx = np.where(y >= level)[0]
    if len(idx) == 0:
        return np.nan
    i = idx[0]
    if i == 0:
        return ages[0]
    return ages[i - 1] + (level - y[i - 1]) / (y[i] - y[i - 1]) * (ages[i] - ages[i - 1])


def one_run(args):
    omega, seed = args
    import sim_v2 as s
    from pysb.simulator import BngSimulator
    from amyloid_model_v2 import model
    ages = s.AGES[::STRIDE]
    sim = BngSimulator(model, tspan=s.TSPAN[::STRIDE])
    df = sim.run(method='ssa', param_values=scaled_params(omega), n_runs=1, seed=seed).dataframe
    suvr = df['SUVR'].values
    alive = df['N_alive'].values / omega
    return (crossing(ages, suvr, 1.5), crossing(ages, 1 - alive, 0.5), suvr, alive)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    import sim_v2 as s
    nums = [a for a in sys.argv[1:] if not a.startswith('--')]
    nruns = int(nums[0]) if nums else 40
    ages = s.AGES[::STRIDE]
    ode = s.run()
    ode_pos = s.crossing_age(ode['SUVR'], 1.5)
    ode_t50 = s.crossing_age(1 - ode['N_alive'], 0.5)

    jobs = [(om, 1000 * i + j + 1) for i, om in enumerate(OMEGAS) for j in range(nruns)]
    with Pool(min(8, os.cpu_count() or 1)) as pool:
        out = pool.map(one_run, jobs, chunksize=1)
    res = {om: [o for (o_om, _), o in zip(jobs, out) if o_om == om] for om in OMEGAS}

    print(f'ODE: amyloid+ at {ode_pos:.2f}, 50% neuron loss at {ode_t50:.2f}\n')
    print(f'{"Omega":>6s} {"V (um^3)":>9s} {"amyloid+ mean ± SD":>20s} {"never by 90":>12s} '
          f'{"50% loss mean ± SD":>20s}')
    summary = []
    for om in OMEGAS:
        pos = np.array([r[0] for r in res[om]])
        t50 = np.array([r[1] for r in res[om]])
        p, t = pos[np.isfinite(pos)], t50[np.isfinite(t50)]
        summary.append((om, np.std(p), np.std(t)))
        print(f'{om:6g} {om / 0.602:9.2f} {np.mean(p):10.2f} ± {np.std(p):5.2f}   {np.mean(~np.isfinite(pos)):10.0%} '
              f'{np.mean(t):10.2f} ± {np.std(t):5.2f}')
    om_arr = np.array([x[0] for x in summary])
    sd_pos = np.array([x[1] for x in summary])
    slope = np.polyfit(np.log(om_arr), np.log(sd_pos), 1)[0]
    print(f'\nSD of amyloid+ age scales as Omega^{slope:.2f} (pure intrinsic noise predicts Omega^-0.5)')
    # extrapolate to one cortical voxel of PET (~(2 mm)^3) and to the whole cortex (~500 cm^3)
    for label, v_um3 in (('one PET voxel, (2 mm)^3', 8e9), ('whole cortex, ~500 cm^3', 5e14)):
        om = 0.602 * v_um3
        sd = np.exp(np.polyval(np.polyfit(np.log(om_arr), np.log(sd_pos), 1), np.log(om)))
        print(f'  extrapolated SD at {label}: {sd:.1e} yr')

    # ---------------------------------------------------------------- figure
    S1, S2 = '#2a78d6', '#eb6834'
    INK, MUTED, GRID = '#222222', '#6b6b6b', '#e6e6e6'
    plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK,
                         'xtick.color': MUTED, 'ytick.color': MUTED})
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.4))

    def style(ax, title, xlabel, ylabel):
        ax.set_title(title, loc='left', fontsize=11.5, fontweight='bold', color=INK)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.grid(True, color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ('top', 'right'):
            ax.spines[sp].set_visible(False)

    for ax, om in ((axes[0], 1), (axes[1], 100)):
        for r in res[om][:20]:
            ax.plot(ages, r[2], color=S1, lw=0.8, alpha=0.45)
        ax.plot(ode.index, ode['SUVR'], color=INK, lw=2, label='ODE (deterministic)')
        ax.axhline(1.5, color=MUTED, lw=1, ls='--')
        ax.text(31, 1.53, 'amyloid-positive (SUVR 1.5)', fontsize=8.5, color=MUTED)
        ax.plot([], [], color=S1, lw=1, label='SSA runs (20 shown)')
        ax.legend(frameon=False, fontsize=9, loc='upper left')
        ax.set_ylim(1.0, 2.9)
        style(ax, f'{"A" if om == 1 else "B"}  SSA, Ω = {om:g}  (V ≈ {om / 0.602:.3g} µm³)',
              'Age (years)', 'Amyloid PET signal (SUVR)')

    ax = axes[2]
    ax.loglog(om_arr / 0.602, sd_pos, 'o-', color=S1, lw=2, ms=7, label='age amyloid+')
    ax.loglog(om_arr / 0.602, [x[2] for x in summary], 's-', color=S2, lw=2, ms=7, label='age 50% neuron loss')
    ref = sd_pos[0] * (om_arr / om_arr[0]) ** -0.5
    ax.loglog(om_arr / 0.602, ref, color=MUTED, lw=1, ls=(0, (3, 3)), label='∝ V^-1/2')
    ax.legend(frameon=False, fontsize=9, loc='lower left')
    style(ax, 'C  Intrinsic spread shrinks with volume', 'Volume (µm³)',
          'SD across SSA runs (years)')
    ax.text(0.97, 0.95, f'one neuron soma ≈ 2,000 µm³\none PET voxel ≈ 8×10⁹ µm³',
            transform=ax.transAxes, ha='right', va='top', fontsize=8.5, color=MUTED)

    fig.suptitle('Amyloid model v2: intrinsic noise (Gillespie SSA) vs system size', x=0.01, ha='left',
                 fontsize=13, fontweight='bold', color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    path = os.path.join(HERE, 'stochastic_v2.png')
    fig.savefig(path, dpi=150, facecolor='white')
    print(f'\nsaved {path}')
    if '--show' in sys.argv:
        plt.show()


if __name__ == '__main__':
    main()
