"""
Beta-amyloid accumulation, neuroinflammation, and neurodegeneration (PySB).

A phenomenological model: all amounts are normalized (arbitrary units),
time is in YEARS. Rates are illustrative, not fitted to data.

Sources: every rate below is ASSUMED. The bracketed numbers on each Parameter
line point to the closest published value in parameter_sources.py (reference
list and per-parameter comparison).

Modules
  1. Abeta production, aggregation (monomer -> oligomer -> plaque)
  2. Clearance by microglia (impaired when activated or senescent)
  3. Inflammation: microglial activation, cytokine release, positive feedback
  4. Neurons: healthy -> stressed -> dead; dead-cell debris fuels inflammation
"""
from pysb import Model, Monomer, Parameter, Initial, Rule, Observable

Model()

# ---------------------------------------------------------------- monomers
Monomer('Abm')                                   # soluble Abeta monomer
Monomer('Abo')                                   # soluble oligomer (toxic)
Monomer('Plq')                                   # fibrillar plaque mass
Monomer('Mg', ['s'], {'s': ['rest', 'act', 'sen']})  # microglia
Monomer('Cyt')                                   # pro-inflammatory cytokines (IL-1b, TNF-a)
Monomer('N', ['s'], {'s': ['h', 'st']})          # neurons: healthy / stressed
Monomer('Deb')                                   # debris from dead neurons (DAMPs)
Monomer('Dead')                                  # cumulative neuron deaths (counter)

# --------------------------------------------------------------- parameters
# Abeta production & aggregation
Parameter('k_prod', 1.0)      # APP -> Abeta (beta/gamma-secretase), per year  [assumed; lit. [1, 2]]
Parameter('k_deg', 0.5)       # enzymatic degradation (neprilysin, IDE)  [assumed; lit. [3]]
Parameter('k_olig', 1.0)      # 2 Abm -> Abo  [assumed; lit. [4]]
Parameter('k_dis', 0.5)       # Abo -> 2 Abm  [assumed; lit. [4]]
Parameter('k_nuc', 0.02)      # Abo -> plaque nucleation  [assumed; lit. [4, 5]]
Parameter('k_grow', 2.0)      # Abo + Plq -> 2 Plq (templated growth)  [assumed; lit. [5]]

# Microglial clearance
Parameter('k_clr_m', 5.0)     # resting microglia clear monomer  [assumed; lit. [6]]
Parameter('k_clr_o', 2.0)     # resting microglia clear oligomer  [assumed; lit. [7]]
Parameter('f_act', 0.3)       # activated microglia clear at 30% efficiency  [assumed; lit. [8]]
Parameter('k_clr_p', 0.05)    # activated microglia clear plaque (slow)  [assumed; lit. [9]]

# Inflammation
Parameter('k_act_o', 2.0)     # oligomer activates microglia  [assumed; lit. [10]]
Parameter('k_act_p', 0.5)     # plaque activates microglia  [assumed; lit. [11]]
Parameter('k_act_c', 1.0)     # cytokine activates microglia (feedback)  [assumed; lit. [12]]
Parameter('k_act_d', 1.0)     # neuron debris activates microglia  [assumed; no published value]
Parameter('k_res', 1.5)       # activated -> resting (resolution)  [assumed; lit. [11]]
Parameter('k_sen', 0.03)      # resting -> senescent (aging)  [assumed; lit. [13, 14]]
Parameter('k_cyt_a', 1.0)     # cytokine release by activated microglia  [assumed; lit. [15]]
Parameter('k_cyt_s', 0.3)     # cytokine release by senescent microglia (SASP)  [assumed; no published value]
Parameter('k_cyt_d', 5.0)     # cytokine decay  [assumed; lit. [12]]

# Neurons
Parameter('k_str_o', 0.5)     # oligomer-induced neuronal stress  [assumed; lit. [16, 17]]
Parameter('k_str_c', 0.5)     # cytokine-induced neuronal stress  [assumed; no published value]
Parameter('k_rec', 1.0)       # stressed -> healthy recovery  [assumed; no published value]
Parameter('k_die', 0.1)       # stressed neuron death  [assumed; lit. [12, 18]]
Parameter('k_dcl', 2.0)       # debris cleared by resting microglia  [assumed; lit. [12]]
Parameter('k_ddeg', 0.5)      # debris passive decay  [assumed; no published value]

# Initial conditions
Parameter('Mg_0', 1.0)       # [normalization (fraction of initial pool)]
Parameter('N_0', 1.0)        # [normalization (fraction of initial pool)]

Initial(Mg(s='rest'), Mg_0)
Initial(N(s='h'), N_0)

# -------------------------------------------------------------------- rules
# Reaction numbers (R#) match the labels in the mechanistic diagram
# (make_mechanism_diagram.py). R3-4 is the reversible oligomerization pair.
# 1. Production, degradation, aggregation
Rule('Ab_production', None >> Abm(), k_prod)  # R1
Rule('Ab_degradation', Abm() >> None, k_deg)  # R2
Rule('oligomerization', Abm() + Abm() | Abo(), k_olig, k_dis)  # R3-4
Rule('plaque_nucleation', Abo() >> Plq(), k_nuc)  # R5
Rule('plaque_growth', Abo() + Plq() >> Plq() + Plq(), k_grow)  # R6

# 2. Microglial clearance (resting = efficient, activated = impaired)
from pysb import Expression
Expression('k_clr_m_act', k_clr_m * f_act)
Expression('k_clr_o_act', k_clr_o * f_act)
Rule('clear_Abm_rest', Mg(s='rest') + Abm() >> Mg(s='rest'), k_clr_m)  # R7
Rule('clear_Abo_rest', Mg(s='rest') + Abo() >> Mg(s='rest'), k_clr_o)  # R8
Rule('clear_Abm_act', Mg(s='act') + Abm() >> Mg(s='act'), k_clr_m_act)  # R9
Rule('clear_Abo_act', Mg(s='act') + Abo() >> Mg(s='act'), k_clr_o_act)  # R10
Rule('clear_Plq_act', Mg(s='act') + Plq() >> Mg(s='act'), k_clr_p)  # R11

# 3. Inflammation
Rule('activate_by_Abo', Mg(s='rest') + Abo() >> Mg(s='act') + Abo(), k_act_o)  # R12
Rule('activate_by_Plq', Mg(s='rest') + Plq() >> Mg(s='act') + Plq(), k_act_p)  # R13
Rule('activate_by_Cyt', Mg(s='rest') + Cyt() >> Mg(s='act') + Cyt(), k_act_c)  # R14
Rule('activate_by_Deb', Mg(s='rest') + Deb() >> Mg(s='act') + Deb(), k_act_d)  # R15
Rule('resolution', Mg(s='act') >> Mg(s='rest'), k_res)  # R16
Rule('senescence', Mg(s='rest') >> Mg(s='sen'), k_sen)  # R17
Rule('cytokine_act', Mg(s='act') >> Mg(s='act') + Cyt(), k_cyt_a)  # R18
Rule('cytokine_sen', Mg(s='sen') >> Mg(s='sen') + Cyt(), k_cyt_s)  # R19
Rule('cytokine_decay', Cyt() >> None, k_cyt_d)  # R20

# 4. Neurons
Rule('stress_by_Abo', N(s='h') + Abo() >> N(s='st') + Abo(), k_str_o)  # R21
Rule('stress_by_Cyt', N(s='h') + Cyt() >> N(s='st') + Cyt(), k_str_c)  # R22
Rule('recovery', N(s='st') >> N(s='h'), k_rec)  # R23
Rule('neuron_death', N(s='st') >> Deb() + Dead(), k_die)  # R24
Rule('debris_clear', Mg(s='rest') + Deb() >> Mg(s='rest'), k_dcl)  # R25
Rule('debris_decay', Deb() >> None, k_ddeg)  # R26

# -------------------------------------------------------------- observables
Observable('Ab_monomer', Abm())
Observable('Ab_oligomer', Abo())
Observable('Plaque', Plq())
Observable('Mg_resting', Mg(s='rest'))
Observable('Mg_active', Mg(s='act'))
Observable('Mg_senescent', Mg(s='sen'))
Observable('Cytokine', Cyt())
Observable('N_healthy', N(s='h'))
Observable('N_stressed', N(s='st'))
Observable('N_total', N())
Observable('N_dead', Dead())
